"""Rejeu des preuves légères de chaque phase. Usage : python outils/rejouer.py [N|tout] [--complet]
Chaque phase a un verdict officiel attendu (PASS ou PARTIEL, lu dans 00-DIRECTION/phase-N-verdict.md). Le rejeu mesure,
déclare ce qu'il obtient et compare. Code 0 seulement si TOUTES les phases rejouées obtiennent PASS ; code 1 si au moins une est PARTIEL ou FAIL (le détail par phase reste dans le JSON). Écrit preuves/rejeu-<date>.json."""
import csv
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
PY = str(R / ".venv" / "bin" / "python")
SEUILS = {"fidelite": 0.90, "citations_exactes": 0.95, "refus": 0.90, "clarification": 0.80}
ATTENDU = {"0": "PASS", "1": "PASS", "2": "PASS", "3": "PASS", "3b": "PASS", "6": "PASS"}
CORPUS = R / "corpus-fictif" / "SharePoint"
cr = []


def run(cmd, env=None, timeout=3600):
    r = subprocess.run(cmd, cwd=R, capture_output=True, text=True, env=env, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr)


def crit(phase, nom, valeur, ok):
    cr.append({"phase": phase, "critere": nom, "valeur": valeur, "resultat": "PASS" if ok else "FAIL"})


def p0():
    tmp = Path(tempfile.mkdtemp(prefix="rejeu-corpus-"))
    c, o = run([PY, "outils/gen_corpus.py", str(tmp / "c")])
    n = sum(1 for f in (tmp / "c").rglob("*") if f.is_file())
    exts = sorted({f.suffix for f in (tmp / "c").rglob("*") if f.is_file()})
    crit("0", "gen_corpus PASS, 9 fichiers, PDF Word JPG", f"code {c} ; {n} fichiers ; {exts}", c == 0 and n == 9 and exts == [".docx", ".jpg", ".pdf"])
    shutil.rmtree(tmp, ignore_errors=True)
    lignes = list(csv.DictReader(open(R / "preuves/phase-0/jeu-or.csv", encoding="utf-8")))
    cats = {k: sum(1 for l in lignes if l["categorie"] == k) for k in ("texte", "version", "clarification", "hors_corpus")}
    crit("0", "jeu d'or >= 40 questions, 4 catégories", cats, len(lignes) >= 40 and all(cats.values()))
    reel = [m for m in ("kenny", "u-pull", "upull") for f in ("outils/gen_corpus.py", "preuves/phase-0/jeu-or.csv")
            if m in (R / f).read_text(encoding="utf-8").lower()]
    crit("0", "aucune donnée réelle (Kenny, U-Pull) dans le corpus et le jeu", reel, not reel)


def p1():
    c, o = run([PY, "-m", "unittest", "discover", "-s", "tests"])
    crit("1", "tests unitaires code 0", f"code {c} ; " + o.strip().splitlines()[-1], c == 0)


def p2():
    sorties = [json.loads(l) for l in run(["./rag.sh", "update"])[1].splitlines() if l.startswith("{")]
    crit("2", "update : traites=0 partout", [s["traites"] for s in sorties], bool(sorties) and all(s["traites"] == 0 for s in sorties))
    n = sum(1 for f in CORPUS.rglob("*") if f.is_file())
    crit("2", "couverture : fichiers indexés = fichiers du corpus, 0 illisible",
         f"{sum(s['pris_en_charge'] for s in sorties)} = {n}",
         sum(s["pris_en_charge"] for s in sorties) == n and all(s["illisibles"] == 0 for s in sorties))
    crit("2", "toutes les pages lues (14 passages : 10 pages PDF + 3 Word + 1 image)", sum(s["passages"] for s in sorties),
         sum(s["passages"] for s in sorties) >= 14)


def p3():
    m = json.load(open(R / "preuves/phase-3/metriques.json"))
    for k, s in SEUILS.items():
        crit("3", f"{k} >= {s}", m[k], m[k] is not None and m[k] >= s)
    crit("3", "mauvaise version Odoo/NKS = 0", m["mauvaise_version"], m["mauvaise_version"] == 0)
    crit("3", "plan numéroté >= 0,95", m["plan_numerote"], m["plan_numerote"] >= 0.95)


def p3b():
    c, o = run([PY, "-m", "unittest", "tests.test_cockpit"])
    crit("3b", "test_cockpit code 0", f"code {c}", c == 0)


def p6():
    """Phase 6 en léger : exporter l'index dans une archive, puis vérifier avec gitleaks qu'aucun secret ne part."""
    tmp = Path(tempfile.mkdtemp(prefix="rejeu-mig-")).resolve()
    arch = tmp / "rag.tar.gz"
    c, o = run(["./rag.sh", "export", str(arch)])
    crit("6", "export code 0", o.strip()[-120:], c == 0 and arch.exists())
    c, o = run(["gitleaks", "detect", "--source", ".", "--redact", "--no-banner", "--config", "outils/gitleaks.toml"])
    crit("6", "gitleaks 0 fuite", o.strip()[-100:], c == 0)
    shutil.rmtree(tmp, ignore_errors=True)


PHASES = {"0": p0, "1": p1, "2": p2, "3": p3, "3b": p3b, "6": p6}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    complet = "--complet" in sys.argv
    cible = args[0] if args else "tout"
    liste = list(PHASES) if cible == "tout" else [cible]
    for p in liste:
        if p not in PHASES:
            print(f"phase {p} : pas de rejeu automatique (phases 4 et 5 : documents et vidéo)")
            continue
        PHASES[p]()
    if complet:
        c, o = run([PY, "outils/evaluer.py", "--jeu", "preuves/phase-0/jeu-or.csv", "--sortie", "preuves/phase-3"], timeout=7200)
        crit("3", "évaluation complète (--complet) code 0", f"code {c}", c == 0)
        if "3" in liste:
            cr[:] = [x for x in cr if x["phase"] != "3" or "complet" in x["critere"]]
            p3()
    bilan, ok = {}, True
    for p in liste:
        if p not in PHASES:
            continue
        mes = [x for x in cr if x["phase"] == p and "FAIL attendu" not in x["critere"]]
        seuil = [x for x in cr if x["phase"] == p and "FAIL attendu" in x["critere"]]
        obtenu = "PASS" if all(x["resultat"] == "PASS" for x in mes + seuil) else ("PARTIEL" if all(x["resultat"] == "PASS" for x in mes) else "FAIL")
        bilan[p] = {"obtenu": obtenu, "attendu": ATTENDU[p], "conforme": obtenu == ATTENDU[p]}
        ok &= obtenu == ATTENDU[p]
    tout_pass = bool(bilan) and all(b["obtenu"] == "PASS" for b in bilan.values())
    sortie = {"date": datetime.datetime.now().isoformat(timespec="seconds"), "criteres": cr, "phases": bilan, "global": "OK" if ok else "ECART", "tout_pass": tout_pass}
    f = R / "preuves" / f"rejeu-{datetime.date.today()}.json"
    f.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    for p, b in bilan.items():
        print(f"phase {p} : obtenu {b['obtenu']}, attendu {b['attendu']}")
    print(sortie["global"], str(f))
    return 0 if tout_pass else 1


if __name__ == "__main__":
    sys.exit(main())
