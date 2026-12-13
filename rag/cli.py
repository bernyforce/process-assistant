"""Module cli : connect, disconnect, update, status, ask, search, serve, export, import."""
import argparse
import hashlib
import json
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

import yaml

from . import client, config, decoupage, extraction, index, ingestion, interface, plan, recherche, reponse


def _sortie(obj):
    print(json.dumps(obj, ensure_ascii=False))


# ---------- connect / disconnect ----------
def cmd_connect(a):
    """Branche un dossier : l'ajoute à dossiers.yaml avec un nom de collection stable.
    Rien n'est lu ici ; la lecture et l'indexation se font avec `update`."""
    chemin = Path(a.dossier).expanduser().resolve()
    if not chemin.is_dir():
        print(f"Dossier introuvable: {chemin}", file=sys.stderr)
        return 1
    liste = config.dossiers()
    nom = config.nom_collection(chemin)
    if not any(d["chemin"] == str(chemin) for d in liste):
        liste.append({"chemin": str(chemin), "collection": nom})
        config.ecrire_dossiers(liste)
    _sortie({"connecte": str(chemin), "collection": nom})
    return 0


def cmd_disconnect(a):
    chemin = str(Path(a.dossier).expanduser().resolve())
    liste = config.dossiers()
    cible = [d for d in liste if d["chemin"] == chemin]
    if not cible:
        print(f"Dossier non branché: {chemin}", file=sys.stderr)
        return 0
    config.ecrire_dossiers([d for d in liste if d["chemin"] != chemin])
    for d in cible:
        shutil.rmtree(config.dossier_collection(d["collection"]), ignore_errors=True)
    _sortie({"deconnecte": chemin, "collections_supprimees": [d["collection"] for d in cible]})
    return 0


# ---------- update ----------
def _embeddings_par_lots(textes, taille=16):
    vecs = []
    for i in range(0, len(textes), taille):
        vecs.extend(client.embeddings("embeddings", textes[i:i + taille]))
    return vecs


def _meta_conflit(collection):
    """Rend un message si la meta de la collection diffère du bloc embeddings, sinon None."""
    if not (config.dossier_collection(collection) / "index.db").exists():
        return None
    ix = index.Index(collection, creer=False)
    try:
        meta = ix.meta()
    finally:
        ix.fermer()
    if not meta:
        return None
    modele = client.bloc("embeddings")["modele"]
    if meta.get("modele_embeddings") != modele:
        return f"modèle d'embeddings changé ({meta.get('modele_embeddings')} -> {modele})"
    try:
        dim = len(client.embeddings("embeddings", ["test"])[0])
    except Exception:
        return None
    if str(dim) != meta.get("dimension"):
        return f"dimension d'embeddings changée ({meta.get('dimension')} -> {dim})"
    return None


def _maj_collection(entree, complet, reg):
    """Met à jour l'index d'un dossier branché et rend des compteurs (traités, inchangés, retirés...).
    Un fichier dont l'empreinte n'a pas changé n'est pas relu : la seconde mise à jour coûte presque rien.
    Un fichier illisible est noté dans illisibles.json et ne bloque pas les autres."""
    nom, dossier = entree["collection"], Path(entree["chemin"])
    rep = config.dossier_collection(nom)
    if complet:
        shutil.rmtree(rep, ignore_errors=True)
    stats = {"collection": nom, "pris_en_charge": 0, "traites": 0, "inchanges": 0, "retires": 0,
             "illisibles": 0, "passages": 0, "exclus": 0}
    if not dossier.is_dir():
        config.journaliser(dossier, "dossier branché introuvable")
        print(f"Dossier introuvable: {dossier}", file=sys.stderr)
        stats["erreur"] = "dossier introuvable"
        return stats
    ix = index.Index(nom)
    illisibles = []
    try:
        connus = ix.fichiers()
        vus = set()
        for rec in ingestion.parcourir(nom, dossier, reg):
            st = rec["statut"]
            if st.startswith("exclu_"):
                stats["exclus"] += 1
                continue
            if st.startswith("illisible"):
                illisibles.append({"relatif": rec["relatif"], "erreur": st})
                config.journaliser(rec["chemin"], st)
                continue
            stats["pris_en_charge"] += 1
            vus.add(rec["relatif"])
            if connus.get(rec["relatif"]) == rec["sha256"]:
                stats["inchanges"] += 1
                continue
            try:
                unites = extraction.extraire(rec["chemin"], rec["relatif"], reg)
                passages = decoupage.decouper(unites, reg)
                vecs = _embeddings_par_lots([p["texte"] for p in passages]) if passages else []
                if vecs and not ix.meta():
                    ix.definir_meta(client.bloc("embeddings")["modele"], len(vecs[0]))
                ix.ajouter_fichier(rec, passages, vecs)
                stats["traites"] += 1
            except Exception as e:
                config.journaliser(rec["chemin"], e)
                illisibles.append({"relatif": rec["relatif"], "erreur": str(e)[:300]})
                ix.retirer_fichier(rec["relatif"])
        for rel in set(connus) - vus:
            ix.retirer_fichier(rel)
            stats["retires"] += 1
        stats["passages"] = ix.nb_passages()
    finally:
        ix.fermer()
    stats["illisibles"] = len(illisibles)
    (rep / "illisibles.json").write_text(json.dumps(illisibles, ensure_ascii=False, indent=1), encoding="utf-8")
    return stats


def cmd_update(a):
    """Indexe tous les dossiers branchés. Refuse (code 2) si le modèle d'embeddings a changé sans --full."""
    reg = config.reglages()
    cibles = [d for d in config.dossiers() if not a.collection or d["collection"] == a.collection]
    if not a.full:
        conflits = []
        for d in cibles:
            m = _meta_conflit(d["collection"])
            if m:
                conflits.append(f"{d['collection']}: {m}")
        if conflits:
            for c in conflits:
                print("AVERTISSEMENT: " + c, file=sys.stderr)
            print("Refus : relancez avec --full pour réindexer avec le nouveau modèle.", file=sys.stderr)
            return 2
    code = 0
    for d in cibles:
        st = _maj_collection(d, a.full, reg)
        if "erreur" in st:
            code = 1
        _sortie(st)
    return code


# ---------- status / search / ask / serve ----------
def cmd_status(a):
    sortie = {"modeles": {r: {k: v for k, v in config.modeles()[r].items() if k in ("base_url", "modele", "actif")}
                          for r in config.modeles()}, "collections": []}
    for d in config.dossiers():
        info = {"collection": d["collection"], "chemin": d["chemin"], "passages": 0, "fichiers": 0}
        if (config.dossier_collection(d["collection"]) / "index.db").exists():
            ix = index.Index(d["collection"], creer=False)
            try:
                info.update(passages=ix.nb_passages(), fichiers=len(ix.fichiers()), meta=ix.meta())
            finally:
                ix.fermer()
        sortie["collections"].append(info)
    print(json.dumps(sortie, ensure_ascii=False, indent=1))
    return 0


def cmd_search(a):
    res = recherche.chercher(a.question, config.reglages())
    if a.json:
        _sortie(res)
        return 0
    for r in res:
        print(f"{r['score']:.4f} cos={r['cosinus']:.3f} {r['relatif']}, page {r['page']} [{r['collection']}]")
        print("   " + r["texte"].replace("\n", " ")[:160])
    return 0


def cmd_ask(a):
    reg = config.reglages()
    rep = plan.planifier(a.question, reg, a.date)
    if a.json:
        _sortie(rep)
    else:
        print(rep["texte"])
        for s in rep["sources"]:
            print(f"  [{s['n']}] {s['fichier']}, page {s['page']}")
    return 0


def cmd_serve(a):
    interface.servir(a.port)
    return 0


# ---------- export / import ----------
def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cmd_export(a):
    """Met config, modèles, dossiers et index dans une archive tar.gz, avec un MANIFEST.json de SHA-256.
    Le manifeste permet à l'import de prouver que rien n'a été abîmé pendant le transport."""
    fichiers = {"config.yaml": config.fichier_config(), "modeles.yaml": config.fichier_modeles(),
                "dossiers.yaml": config.fichier_dossiers()}
    base = config.data() / "collections"
    if base.exists():
        for p in sorted(base.rglob("*")):
            if p.is_file():
                fichiers["collections/" + str(p.relative_to(base))] = p
    manifeste = {nom: _sha(p) for nom, p in fichiers.items() if Path(p).exists()}
    with tempfile.TemporaryDirectory() as tmp:
        mf = Path(tmp) / "MANIFEST.json"
        mf.write_text(json.dumps(manifeste, indent=1, sort_keys=True), encoding="utf-8")
        with tarfile.open(a.fichier, "w:gz") as t:
            for nom, p in fichiers.items():
                if Path(p).exists():
                    t.add(str(p), arcname=nom)
            t.add(str(mf), arcname="MANIFEST.json")
    _sortie({"export": a.fichier, "fichiers": len(manifeste)})
    return 0


def cmd_import(a):
    """Réinstalle une archive d'export sur une autre machine.
    Sécurité : refuse les chemins absolus ou avec « .. », vérifie chaque SHA du manifeste avant d'écrire.
    --remap ANCIEN=NOUVEAU corrige les chemins des dossiers quand la machine cible les range ailleurs."""
    remap = []
    for r in a.remap or []:
        if "=" not in r:
            print(f"--remap attend ANCIEN=NOUVEAU: {r}", file=sys.stderr)
            return 1
        remap.append(tuple(r.split("=", 1)))
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(a.fichier, "r:gz") as t:
            for m in t.getmembers():
                if not m.isfile() or m.name.startswith("/") or ".." in Path(m.name).parts:
                    print(f"Membre refusé: {m.name}", file=sys.stderr)
                    return 1
            t.extractall(tmp, filter="data")
        manifeste = json.loads((Path(tmp) / "MANIFEST.json").read_text(encoding="utf-8"))
        for nom, sha in manifeste.items():
            if not (Path(tmp) / nom).is_file() or _sha(Path(tmp) / nom) != sha:
                print(f"Manifeste invalide pour {nom}", file=sys.stderr)
                return 1
        for nom in ("config.yaml", "modeles.yaml"):
            if (Path(tmp) / nom).exists():
                dest = config.fichier_config() if nom == "config.yaml" else config.fichier_modeles()
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(Path(tmp) / nom, dest)
        cible = config.data() / "collections"
        src = Path(tmp) / "collections"
        if src.exists():
            for c in src.iterdir():
                shutil.rmtree(cible / c.name, ignore_errors=True)
                cible.mkdir(parents=True, exist_ok=True)
                shutil.copytree(c, cible / c.name)
        d = yaml.safe_load((Path(tmp) / "dossiers.yaml").read_text(encoding="utf-8")) or {}
        liste = d.get("dossiers") or []
        for e in liste:
            for ancien, nouveau in remap:
                if e["chemin"].startswith(ancien):
                    e["chemin"] = nouveau + e["chemin"][len(ancien):]
                    break
        config.fichier_dossiers().parent.mkdir(parents=True, exist_ok=True)
        config.ecrire_dossiers(liste)
    _sortie({"import": a.fichier, "fichiers_verifies": len(manifeste), "dossiers": len(liste)})
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="rag")
    s = p.add_subparsers(dest="cmd", required=True)
    for nom, f in (("connect", cmd_connect), ("disconnect", cmd_disconnect)):
        sp = s.add_parser(nom)
        sp.add_argument("dossier")
        sp.set_defaults(f=f)
    sp = s.add_parser("update")
    sp.add_argument("--full", action="store_true")
    sp.add_argument("--collection")
    sp.set_defaults(f=cmd_update)
    s.add_parser("status").set_defaults(f=cmd_status)
    sp = s.add_parser("search")
    sp.add_argument("question")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(f=cmd_search)
    sp = s.add_parser("ask")
    sp.add_argument("question")
    sp.add_argument("--json", action="store_true")
    sp.add_argument("--date", default=None, help="jour de référence AAAA-MM-JJ (version Odoo ou NKS)")
    sp.set_defaults(f=cmd_ask)
    sp = s.add_parser("serve")
    sp.add_argument("--port", type=int, default=8765)
    sp.set_defaults(f=cmd_serve)
    sp = s.add_parser("export")
    sp.add_argument("fichier")
    sp.set_defaults(f=cmd_export)
    sp = s.add_parser("import")
    sp.add_argument("fichier")
    sp.add_argument("--remap", action="append")
    sp.set_defaults(f=cmd_import)
    a = p.parse_args(argv)
    try:
        return a.f(a)
    except Exception as e:
        config.journaliser(a.cmd, e)
        print(f"Erreur: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
