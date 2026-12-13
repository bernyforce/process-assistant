"""Pages d'explication du cockpit : fiches des modèles, plan du projet (/plan), sources pour apprendre (/apprendre).
Tout est relu à chaque affichage : modeles.yaml, docs/carte-des-fichiers.md, la liste des sources et le contrôle des liens."""
import html
import json
import os
import re
import urllib.parse
from pathlib import Path

from . import config

R = Path(__file__).resolve().parent.parent
SOURCES = Path(os.environ.get("RAG_SOURCES", "/Users/bf/projets/Process Assistant/00-DIRECTION/sources-apprentissage-rag.md"))
LIENS = R / "preuves" / "apprendre" / "json" / "liens.json"
e = html.escape

# Ce que fait chaque rôle : texte d'explication seulement. Le modèle, l'adresse et l'état viennent de modeles.yaml.
ROLES = {
    "reponse": {"role": "Écrit le plan en étapes à partir des passages retrouvés, en citant le fichier et la page.",
                "flux": "Dernière étape : après la recherche (et le reranker s'il est actif).", "phase": "3",
                "code": "rag/plan.py", "inactif": "Sans lui, aucune réponse n'est écrite."},
    "embeddings": {"role": "Transforme chaque morceau de texte en vecteur pour retrouver les passages proches.",
                   "flux": "À l'indexation (chaque passage) puis à chaque question (la question elle-même).", "phase": "2",
                   "code": "rag/index.py", "inactif": "Sans lui, ni indexation ni recherche par le sens."},
    "vision": {"role": "Lit le texte d'une image quand l'OCR tesseract n'en tire pas assez.",
               "flux": "À la lecture des documents, juste après l'OCR.", "phase": "2",
               "code": "rag/vision.py", "inactif": "Seul l'OCR tesseract lit les images ; le modèle de vision n'est jamais appelé."},
    "reranker": {"role": "Reclasse les passages trouvés du plus utile au moins utile avant la réponse.",
                 "flux": "Entre la recherche hybride et le modèle de réponse.", "phase": "3",
                 "code": "rag/reclassement.py", "inactif": "L'ordre de la recherche hybride (fusion RRF) est gardé tel quel."},
}

LEXIQUE = {
    "Embedding": "une liste de nombres qui résume le sens d'un texte ; deux textes proches ont des nombres proches.",
    "OCR": "lecture du texte contenu dans une image.",
    "Index": "la base où sont rangés les passages et leurs vecteurs, pour les retrouver vite.",
    "Reranker": "un modèle qui relit les passages trouvés et les remet dans le meilleur ordre.",
    "GGUF": "le format de fichier des modèles servis par llama-server et Ollama.",
    "llama-server / Ollama": "deux programmes locaux qui chargent un modèle et répondent sur un port.",
}


# ---------- coquille commune ----------
def coquille(titre, corps, actif=""):
    from . import cockpit  # import tardif : cockpit importe ce module
    th = "".join(f'<option value="{k}">{v}</option>' for k, v in cockpit.THEMES)
    nav = "".join(f'<a href="{u}"{" aria-current=page" if u == actif else ""}>{n}</a>'
                  for u, n in (("/", "Cockpit"), ("/?onglet=modeles", "Modèles"), ("/plan", "Plan du projet"),
                               ("/apprendre", "Pour aller plus loin"), ("/visite", "Visite guidée")))
    return f"""<!doctype html><html lang="fr" data-theme="macos"><head><meta charset="utf-8"><title>{e(titre)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{cockpit.CSS}{CSS}</style><script>{cockpit.JS}</script>
<script src="/static/htmx.min.js"></script></head><body id="top"><main>
<h1>{e(titre)}</h1><select class="theme-selector" aria-label="Thème" onchange="setTheme(this.value)">{th}</select>
<nav class="liens">{nav}</nav>{corps}<p><a href="#top">Retour en haut</a></p></main></body></html>"""


CSS = """
nav.liens a{padding:.2rem .5rem;border:1px solid var(--bd);border-radius:var(--r);background:var(--card)}
nav.liens a[aria-current]{background:var(--ac);color:#fff}
.flux{display:flex;flex-wrap:wrap;gap:.3rem;align-items:center;margin:.5rem 0}
.flux a.boite{display:block;padding:.45rem .6rem;border:2px solid var(--ac);border-radius:var(--r);background:var(--card);
 text-decoration:none;color:var(--fg);animation:allume 9s infinite;animation-delay:calc(var(--i)*1s)}
.flux a.boite small{display:block}.flux .fleche{color:var(--ac);font-weight:bold}
.flux a.boite.off{border-style:dashed;opacity:.65}
@keyframes allume{0%,8%{background:var(--ac);color:#fff}12%,100%{background:var(--card)}}
@media (prefers-reduced-motion:reduce){.flux a.boite{animation:none}}
dl.lex dt{font-weight:bold}dl.lex dd{margin:0 0 .4rem 1rem}
code,.chemin{overflow-wrap:anywhere;word-break:break-word}
td,th{overflow-wrap:anywhere}
pre.code{white-space:pre-wrap;word-break:break-word;font-size:13px;max-height:none}
"""


def lexique(cles=None):
    return "<dl class='lex'>" + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in LEXIQUE.items()
                                        if cles is None or k in cles) + "</dl>"


# ---------- modèles ----------
def _port(b):
    return urllib.parse.urlsplit(b.get("base_url", "")).port


def _taille(chemin):
    try:
        return os.path.getsize(chemin)
    except OSError:
        return None


def emplacement(b, req=None):
    """Cherche le fichier du modèle auprès de son service. Rend {chemin, taille, methode} ; chemin None si non trouvé.
    llama-server routeur : /v1/models donne status.args (--model). llama-server simple : /v1/models donne le chemin.
    Ollama : /api/show donne la ligne FROM du Modelfile (même source que `ollama show --modelfile`)."""
    if req is None:
        from .cockpit import _req as req
    base = b["base_url"].rstrip("/")
    racine = re.sub(r"/v1$", "", base)
    modele = b["modele"]
    code, d = req(base + "/models", timeout=2)
    if code == 200 and isinstance(d, dict):
        for m in d.get("data") or []:
            if m.get("id") == modele:
                args = (m.get("status") or {}).get("args") or []
                for opt in ("--model", "-m"):
                    if opt in args and args.index(opt) + 1 < len(args):
                        c = args[args.index(opt) + 1]
                        return {"chemin": c, "taille": _taille(c), "methode": f"GET {base}/models (status.args {opt})"}
        for m in d.get("models") or []:
            c = m.get("model") or m.get("name") or ""
            if c.endswith(".gguf") and modele.lower() in Path(c).name.lower():
                return {"chemin": c, "taille": _taille(c), "methode": f"GET {base}/models (champ model)"}
    code, d = req(racine + "/api/show", {"model": modele}, timeout=3)
    if code == 200 and isinstance(d, dict):
        for l in (d.get("modelfile") or "").splitlines():
            if l.startswith("FROM /"):
                c = l[5:].strip()
                return {"chemin": c, "taille": _taille(c), "methode": f"POST {racine}/api/show (ligne FROM, comme ollama show --modelfile)"}
    return {"chemin": None, "taille": None, "methode": "aucune source n'a donné de chemin"}


def service(b, req=None):
    """Nom du service selon ce qu'il répond. Rend (nom, repond)."""
    if req is None:
        from .cockpit import _req as req
    base = b["base_url"].rstrip("/")
    racine = re.sub(r"/v1$", "", base)
    p = _port(b)
    if req(racine + "/api/version", timeout=2)[0] == 200:
        return f"Ollama (port {p})", True
    code, _ = req(base + "/models", timeout=2)
    if code == 200:
        return f"llama-server (port {p})", True
    return f"service sur le port {p}", False


def fiche(role, b):
    """Partie fixe de la fiche : lue dans modeles.yaml et ROLES, sans appel réseau."""
    info = ROLES.get(role, {"role": "Rôle non décrit.", "flux": "?", "phase": "?", "code": "", "inactif": ""})
    actif = b.get("actif", True) is not False
    return {"role": role, "modele": b.get("modele"), "base_url": b.get("base_url"), "fournisseur": b.get("fournisseur"),
            "actif": actif, "explication": info["role"], "flux": info["flux"], "phase": info["phase"], "code": info["code"],
            "effet_etat": "Actif : il est appelé dans le flux." if actif else "Inactif (actif: false). " + info["inactif"],
            "changer": f"Dans modeles.yaml, bloc « {role}: », ligne « modele: {b.get('modele')} » : remplacer le nom"
                       + ("" if actif else " ; passer « actif: true » pour l'allumer") + "."}


def fiche_complete(role, b, req=None):
    f = fiche(role, b)
    f["service"], f["repond"] = service(b, req)
    f.update({"emplacement": emplacement(b, req)} if f["repond"] else
             {"emplacement": {"chemin": None, "taille": None, "methode": "service muet"}})
    return f


def fiches(req=None):
    return [fiche_complete(r, b, req) for r, b in config.modeles().items()]


def _go(n):
    return f"{n / 1e9:.2f} Go" if n else "taille inconnue"


def fragment_fiches():
    """Fiches sans attente : la partie réseau (service, emplacement) se charge ensuite, une fiche à la fois."""
    cartes = ["<p>Un modèle par rôle, lu dans <code>modeles.yaml</code> à chaque affichage. "
              "<a href='/plan'>Voir où chacun intervient dans le flux</a>.</p>"]
    for role, b in config.modeles().items():
        f = fiche(role, b)
        cartes.append(
            f"<div class='card' id='fiche-{e(role)}'><h3>{e(role)} : {e(str(f['modele']))}</h3>"
            f"<p>{e(f['explication'])}</p><table>"
            f"<tr><th>Dans le flux</th><td>{e(f['flux'])} Phase {e(f['phase'])}. Code : "
            f"<a href='/plan/code/{e(f['code'])}'>{e(f['code'])}</a></td></tr>"
            f"<tr><th>État</th><td>{'<span class=ok>actif</span>' if f['actif'] else '<span class=ko>inactif</span>'} : {e(f['effet_etat'])}</td></tr>"
            f"<tr><th>Service</th><td hx-get='/fragment/fiche-direct?role={urllib.parse.quote(role)}' hx-trigger='load' hx-swap='innerHTML'>"
            f"vérification en cours…</td></tr>"
            f"<tr><th>Comment en changer</th><td>{e(f['changer'])}</td></tr></table></div>")
    cartes.append("<details><summary>Lexique</summary>" + lexique() + "</details>")
    return "".join(cartes)


def fragment_fiche_direct(role):
    b = config.modeles()[role]
    f = fiche_complete(role, b)
    em = f["emplacement"]
    ou = (f"<span class='chemin'>{e(em['chemin'])}</span> ({_go(em['taille'])})" if em["chemin"] else "emplacement non trouvé")
    rep = "<span class=ok>répond</span>" if f["repond"] else "<span class=ko>ne répond pas</span>"
    return (f"{e(f['service'])}, {e(f['base_url'])} : {rep}<br>Sur le disque : {ou}"
            f"<br><small>trouvé par : {e(em['methode'])}</small>")


# ---------- plan du projet ----------
FLUX = [  # (étiquette, explication, lien) ; un rôle de modeles.yaml mène à sa fiche
    ("Documents", "PDF, Word, images du dossier branché", "/plan/code/rag/ingestion.py"),
    ("Lecture et OCR", "texte des pages, OCR des images", "/plan/code/rag/extraction.py"),
    ("vision", "si l'OCR ne suffit pas", None),
    ("Découpage", "passages avec chevauchement", "/plan/code/rag/decoupage.py"),
    ("embeddings", "un vecteur par passage", None),
    ("Index", "SQLite : vecteurs et mots", "/plan/code/rag/index.py"),
    ("Recherche", "sens + mots, fusion RRF", "/plan/code/rag/recherche.py"),
    ("reranker", "remet dans le bon ordre", None),
    ("reponse", "écrit le plan", None),
    ("Plan cité", "étapes avec fichier et page", "/plan/code/rag/plan.py"),
]
CODE_OK = {l[len("/plan/code/"):] for _, _, l in FLUX if l} | {v["code"] for v in ROLES.values()} | {
    "rag/client.py", "rag/cockpit.py", "rag/config.py", "modeles.yaml", "config.yaml"}

DOSSIERS = {  # une ligne par dossier ; le détail fichier par fichier vient de docs/carte-des-fichiers.md
    "00-DIRECTION": "mandats, rapports et verdicts de chaque phase",
    "contrats": "formats JSON échangés entre les modules",
    "corpus-fictif": "documents SharePoint inventés, pour tester sans données réelles",
    "notebooks": "carnets Jupyter et Colab, un par phase",
    "outils": "scripts de contrôle, de documentation et de rejeu",
    "rag": "le code du RAG : lecture, découpage, index, recherche, réponse, cockpit",
    "tests": "tests unitaires, avec de faux serveurs de modèles",
    ".": "fichiers à la racine : documents de cadrage, configuration, lanceurs",
}


def carte_fichiers():
    """Lit docs/carte-des-fichiers.md et regroupe les lignes par dossier de premier niveau."""
    groupes = {}
    try:
        lignes = (R / "docs" / "carte-des-fichiers.md").read_text(encoding="utf-8").splitlines()
    except OSError:
        return groupes
    for l in lignes:
        m = re.match(r"\|\s*`([^`]+)`\s*\|\s*(.*?)\s*\|\s*$", l)
        if m:
            d = m.group(1).split("/", 1)[0] if "/" in m.group(1) else "."
            groupes.setdefault(d, []).append((m.group(1), m.group(2)))
    return groupes


def _compte(p):
    try:
        return sum(1 for x in Path(p).rglob("*") if x.is_file())
    except OSError:
        return 0


def page_plan():
    from . import visite
    mods = config.modeles()
    boites = []
    for i, (n, x, lien) in enumerate(FLUX):
        off = ""
        if lien is None:
            b = mods.get(n, {})
            off = "" if b.get("actif", True) is not False else " off"
            x = f"{x} ({b.get('modele', '?')}{', inactif' if off else ''})"
            lien = f"/?onglet=modeles#fiche-{n}"
        boites.append(f"<a class='boite{off}' style='--i:{i}' href='{e(lien)}'>{e(n)}<small>{e(x)}</small></a>")
    flux = "<span class='fleche' aria-hidden='true'>→</span>".join(boites)
    arbo = "".join(
        f"<details><summary><code>{e(d)}/</code> : {e(DOSSIERS.get(d, 'dossier du projet'))} ({len(fs)} fichiers)</summary>"
        f"<table>{''.join(f'<tr><td><code>{e(c)}</code></td><td>{e(r)}</td></tr>' for c, r in fs)}</table></details>"
        for d, fs in sorted(carte_fichiers().items()))
    donnees = [("Corpus (dossiers branchés)", [d.get("chemin", str(d)) if isinstance(d, dict) else str(d) for d in config.dossiers()]),
               ("Index", [str(Path(config.data()) / "collections")]), ("Preuves", [str(R / "preuves")]),
               ("Vidéos", [str(visite.VIDEOS)]), ("Notebooks", [str(R / "notebooks")])]
    lignes = "".join(f"<tr><th>{e(n)}</th><td>{'<br>'.join(f'<code>{e(c)}</code> ({_compte(c)} fichiers)' for c in cs) or 'aucun'}</td></tr>"
                     for n, cs in donnees)
    vids = "".join(f"<li><a href='{e(c['video'])}'>{e(c['num'])} · {e(c['titre'])}</a></li>" if c["video"]
                   else f"<li>{e(c['num'])} · {e(c['titre'])} : vidéo absente</li>" for c in visite.cartes())
    corps = (f"<div class='card'><h2>Le flux, de gauche à droite</h2><p>Chaque boîte s'allume à son tour. "
             f"Cliquez pour ouvrir la fiche du modèle ou le fichier de code. Une boîte en pointillé est un modèle inactif.</p>"
             f"<div class='flux'>{flux}</div>{lexique()}</div>"
             f"<div class='card'><h2>Le dépôt, dossier par dossier</h2><p>Détail lu dans <code>docs/carte-des-fichiers.md</code> "
             f"(hors <code>preuves/</code> et <code>docs/</code>).</p>{arbo}</div>"
             f"<div class='card'><h2>Où vivent les données</h2><table>{lignes}</table></div>"
             f"<div class='card'><h2>Les vidéos</h2><ul>{vids}</ul></div>")
    return coquille("Plan du projet", corps, "/plan")


def page_code(chemin):
    """Fichier de code en lecture seule, seulement s'il est dans la liste CODE_OK. None sinon."""
    if chemin not in CODE_OK or not (R / chemin).is_file():
        return None
    texte = (R / chemin).read_text(encoding="utf-8", errors="replace")
    return coquille(chemin, f"<p><a href='/plan'>Retour au plan</a></p><pre class='code card'>{e(texte)}</pre>", "/plan")


# ---------- pour aller plus loin ----------
def sources(texte=None):
    """Entrées de la liste marquées « vérifié ». Rend une liste de dicts (titre, auteur, annee, url, type, niveau, pourquoi, theme)."""
    if texte is None:
        try:
            texte = SOURCES.read_text(encoding="utf-8")
        except OSError:
            return []
    res, cur, theme = [], None, ""
    for l in texte.splitlines() + [""]:
        if l.startswith("## "):
            theme = re.sub(r"^\d+\.\s*", "", l[3:].strip())
            if cur:
                res.append(cur)
            cur = None
            continue
        m = re.match(r"^\d+\.\s+\*\*(.+?)\*\*\s*$", l)
        if m:
            if cur:
                res.append(cur)
            cur = {"titre": m.group(1), "theme": theme, "verifie": False}
            continue
        if cur is None:
            continue
        s = l.strip().lstrip("-").strip()
        m = re.match(r"Auteurs? : (.*?) \| Année : (.*)", s)
        if m:
            cur["auteur"], cur["annee"] = m.group(1), m.group(2)
        m = re.match(r"Type : (.*?) \| Niveau : (.*)", s)
        if m:
            cur["type"], cur["niveau"] = m.group(1), m.group(2)
        if s.startswith("URL : "):
            cur["url"] = s[6:].strip()
        if s.startswith("Pourquoi : "):
            cur["pourquoi"] = s[11:].strip()
        if s.startswith("vérifié"):
            cur["verifie"] = True
    return [x for x in res if x["verifie"] and x.get("url")]


def controles():
    try:
        d = json.loads(LIENS.read_text(encoding="utf-8"))
        return d.get("date", ""), {x["url"]: x for x in d.get("liens", [])}
    except (OSError, ValueError):
        return "", {}


def page_apprendre():
    date, ctl = controles()
    lignes, theme = [], None
    for s in sources():
        if s["theme"] != theme:
            theme = s["theme"]
            lignes.append(f"<h2>{e(theme)}</h2>")
        c = ctl.get(s["url"])
        etat = (f"<span class=ok>lien {c['code']}</span>" if c and c.get("ok") else
                f"<span class=ko>lien {c['code'] if c else 'non contrôlé'}</span>")
        lignes.append(f"<div class='card'><h3><a href='{e(s['url'], quote=True)}' target='_blank' rel='noopener'>{e(s['titre'])}</a></h3>"
                      f"<p>{e(s.get('auteur', '?'))} | {e(s.get('annee', '?'))} | {e(s.get('type', '?'))} | niveau {e(s.get('niveau', '?'))} | {etat}</p>"
                      f"<p>{e(s.get('pourquoi', ''))}</p></div>")
    intro = (f"<p>Sources ouvertes et vérifiées une à une. Liens contrôlés le {e(date) or '(jamais)'} "
             f"(code HTTP 200 ou 3xx attendu). Niveau : débutant, intermédiaire ou avancé.</p>")
    return coquille("Pour aller plus loin", intro + ("".join(lignes) or "<p>Aucune source vérifiée trouvée.</p>"), "/apprendre")


# ---------- routes ----------
def get(h, u, p):
    """GET des pages d'explication. True si la route est connue."""
    if u.path == "/plan":
        h._rendre(page_plan())
        return True
    if u.path.startswith("/plan/code/"):
        t = page_code(urllib.parse.unquote(u.path[len("/plan/code/"):]))
        h._rendre(t, type_="text/html; charset=utf-8") if t else h._rendre("introuvable", 404, "text/plain; charset=utf-8")
        return True
    if u.path == "/apprendre":
        h._rendre(page_apprendre())
        return True
    if u.path == "/api/modeles":
        h._rendre(json.dumps(fiches(), ensure_ascii=False, default=str), type_="application/json")
        return True
    if u.path == "/fragment/fiches":
        h._rendre(fragment_fiches())
        return True
    if u.path == "/fragment/fiche-direct":
        if p.get("role") not in config.modeles():
            h._rendre("rôle inconnu", 400, "text/plain; charset=utf-8")
        else:
            h._rendre(fragment_fiche_direct(p["role"]))
        return True
    return False
