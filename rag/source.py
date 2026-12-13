"""Sources cliquables : GET /source sert un fichier d'un dossier connecté, POST /source/ouvrir l'ouvre dans l'app du Mac."""
import html
import json
import mimetypes
import subprocess
import urllib.parse
from pathlib import Path

from . import config, visite

# Formats que le navigateur affiche lui-même ; les autres passent par « open ».
AFFICHABLES = {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".txt", ".md", ".html", ".htm"}


def racines():
    return [Path(d["chemin"]).expanduser().resolve() for d in config.dossiers() if d.get("chemin")]


def resoudre(f):
    """Chemin réel du fichier `f` (relatif à un dossier connecté, ou absolu).
    Renvoie (code, chemin) : 200 si présent dans un dossier connecté, 403 s'il en sort, 404 s'il est absent."""
    if not f or "\x00" in f:
        return 403, None
    trouve_hors = False
    for r in racines():
        brut = Path(f) if Path(f).is_absolute() else r / f
        reel = brut.resolve()
        if not reel.is_relative_to(r):
            trouve_hors = True
            continue
        if reel.is_file():
            return 200, reel
    return (403, None) if trouve_hors else (404, None)


def lien(fichier, page):
    """Lien HTML vers la source : PDF ou image dans un nouvel onglet, autre format ouvert dans l'app du Mac."""
    q = urllib.parse.urlencode({"f": fichier, "p": page})
    texte = f"{fichier}, page {page}"
    if Path(fichier).suffix.lower() in AFFICHABLES:
        ancre = f"#page={int(page)}" if str(page).isdigit() and fichier.lower().endswith(".pdf") else ""
        return f'<a href="/source?{html.escape(q, quote=True)}{ancre}" target="_blank" rel="noopener">{html.escape(texte)}</a>'
    vals = html.escape(json.dumps({"f": fichier}), quote=True)
    return (f'<a href="#" hx-post="/source/ouvrir" hx-vals="{vals}" hx-swap="none" '
            f'title="Ouvre le fichier dans son application">{html.escape(texte)}</a>')


def ouvrir_mac(chemin):
    """Lance `open <fichier>`. Remplaçable dans les tests."""
    return subprocess.run(["open", str(chemin)], capture_output=True, timeout=20).returncode


def get(h, u, p):
    if u.path != "/source":
        return False
    code, chemin = resoudre(p.get("f", ""))
    if code != 200:
        h._rendre({403: "accès refusé", 404: "fichier absent"}[code], code, "text/plain; charset=utf-8")
        return True
    type_ = mimetypes.guess_type(chemin.name)[0] or "application/octet-stream"
    if chemin.suffix.lower() not in AFFICHABLES:
        type_ = "application/octet-stream"
    h._rendre(chemin.read_bytes(), type_=type_)
    return True


def post(h, chemin_url, p):
    if chemin_url != "/source/ouvrir":
        return False
    if not visite.origine_ok(h):
        h._rendre(json.dumps({"erreur": "origine refusée"}, ensure_ascii=False), 403, "application/json")
        return True
    code, chemin = resoudre(p.get("f", ""))
    if code != 200:
        h._rendre(json.dumps({"erreur": {403: "accès refusé", 404: "fichier absent"}[code]}, ensure_ascii=False), code, "application/json")
    else:
        h._rendre(json.dumps({"ouvert": chemin.name, "code": ouvrir_mac(chemin)}, ensure_ascii=False), type_="application/json")
    return True
