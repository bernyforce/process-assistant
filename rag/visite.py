"""Visite guidée du cockpit : route /visite, vidéos en lecture seule, liste blanche de tests."""
import json
import os
import re
import shlex
import subprocess
import urllib.parse
from pathlib import Path

from rag import terminal

R = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
VIDEOS = Path(os.environ.get("RAG_VIDEOS", "/Users/bf/projets/Process Assistant/05-Livrables/videos/mp4"))
PY = str(R / ".venv" / "bin" / "python")
UT = [PY, "-m", "unittest"]

# Liste blanche fixe : le navigateur n'envoie qu'une clé, jamais une commande.
LISTE_BLANCHE = {
    "brancher": UT + ["tests.test_plug_and_play"],
    "decouper": UT + ["tests.test_contrats"],
    "repondre": UT + ["tests.test_phase3"],
    "garde-fous": UT + ["tests.test_plan", "-k", "clarification", "-k", "refus"],
    "version": UT + ["tests.test_plan", "-k", "version", "-k", "date"],
    "cockpit": UT + ["tests.test_cockpit", "tests.test_visite"],
    "rejouer": UT + ["tests.test_plan", "tests.test_contrats", "tests.test_cockpit"],
    "explicabilite": [PY, "outils/docs_pa.py", "--verif"],
    "migration": UT + ["tests.test_export_import"],
}

CARTES = [
    ("01", "brancher", "Brancher les documents",
     "Je donne au RAG le chemin d'un dossier, par exemple le dossier SharePoint fictif. L'outil lit les PDF, les fichiers Word et les images qu'il y trouve. Un fichier illisible est listé, il ne bloque pas le reste.",
     "Which form does HR use to create the new employee file?"),
    ("02", "decouper", "Découper et indexer",
     "Chaque document est coupé en petits passages, page par page. Chaque passage reçoit une empreinte numérique (embedding) calculée en local. Une seconde mise à jour ne retraite que les fichiers modifiés.",
     "Comment rembourser un client ?"),
    ("03", "repondre", "Répondre par un plan sourcé",
     "Je pose une question en langage courant. Le RAG retrouve les meilleurs passages et rédige un plan en étapes. Chaque étape cite le fichier et la page d'où elle vient.",
     "Comment accueillir un employé saisonnier ?"),
    ("04", "garde-fous", "Garde-fous",
     "Si la question sort des documents, le RAG refuse au lieu d'inventer. Si la question est ambiguë, il demande une précision. Il ne répond jamais sans source.",
     "What is the vacation policy for managers?"),
    ("05", "version", "Version selon la date",
     "Une procédure peut changer à une date donnée, par exemple le passage de NKS à Odoo. Le RAG choisit la version valable à la date de la question. Sans date, il prend celle du jour.",
     "How do I close the cash register? (date 2027-04-15)"),
    ("06", "cockpit", "Cockpit web",
     "Le cockpit est une page locale pour poser des questions sans terminal. Il montre aussi l'état des modèles et permet de les charger ou de les basculer. Tout reste sur la machine.",
     "What float stays in the cash drawer at closing?"),
    ("07", "rejouer", "Preuve : rejouer",
     "Une seule commande, ./rejouer.sh tout, rejoue les preuves de chaque phase. Elle compare le résultat obtenu au résultat attendu. Elle écrit un fichier JSON daté dans preuves.",
     "Which form does HR use to create the new employee file?"),
    ("P4", "explicabilite", "Phase 4 : explicabilité",
     "La documentation montre le code qui décide, extrait du vrai fichier au moment de la génération. Les extraits ne peuvent donc pas dériver du code. Un carnet Colab et des captures complètent l'ensemble.",
     "How does a manager request a badge and computer accounts for a new hire?"),
    ("P6", "migration", "Phase 6 : migration",
     "L'index s'exporte en une archive et se réimporte sur une autre machine. La migration a été rejouée pour le prouver. Un scan gitleaks vérifie qu'aucun secret ne part avec.",
     "What is the steel-toe boot allowance for new employees?"),
]


# Commandes « Essayer » : celles tapées dans la vidéo de chaque carte (journaux/brique-NN-*.journal.log).
# Le navigateur n'envoie qu'une clé et un index ; la commande vient toujours de cette table.
JOURNAUX = Path(os.environ.get("RAG_JOURNAUX", "/Users/bf/projets/Process Assistant/05-Livrables/videos/journaux"))
COMMANDES = {
    "brancher": ["ls corpus-fictif/SharePoint/*", "./rag.sh connect corpus-fictif/SharePoint", "./rag.sh update"],
    "decouper": ["./rag.sh update", './rag.sh search "remboursement client" | head -4'],
    "repondre": ['./rag.sh ask "Comment accueillir un employé saisonnier ?"'],
    "garde-fous": ['./rag.sh ask "What is the vacation policy for managers?"',
                   './rag.sh ask "Which tax forms does a new hire fill?"'],
    "version": ['./rag.sh ask "How do I close the cash register?" --date 2026-11-01',
                './rag.sh ask "How do I close the cash register?" --date 2027-04-15'],
    # La vidéo 06 montre le cockpit dans le navigateur, sans ligne « $ » : commande de REJOUER.md.
    "cockpit": ["./rag.sh serve"],
    "rejouer": ["./rejouer.sh tout 2>&1 | tail -12"],
    "explicabilite": [".venv/bin/python outils/docs_pa.py --verif"],
    "migration": [".venv/bin/python -m unittest tests.test_export_import"],
    "complet": ["./rejouer.sh tout"],
}
ORIGINES = {"127.0.0.1:8765", "localhost:8765"}
TTYD_PORT = int(os.environ.get("RAG_TTYD_PORT", "7681"))  # ttyd sur 127.0.0.1 (rag/terminal.py)


def script_terminal(commande, depot=R):
    """Script AppleScript : nouvelle fenêtre Terminal dans le dépôt, commande posée à l'invite (print -z), non exécutée."""
    sh = f"cd {shlex.quote(str(depot))} && print -z -- {shlex.quote(commande)}"
    sh = sh.replace("\\", "\\\\").replace('"', '\\"')
    return f'tell application "Terminal"\n  do script "{sh}"\n  activate\nend tell'


def osascript(script):
    """Lance osascript. Remplaçable dans les tests (visite.osascript = ...)."""
    return subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=20).returncode


def ouvrir_terminal(cle, index=0):
    """Ouvre Terminal avec la commande n° index de la carte. KeyError/IndexError si hors table."""
    commande = COMMANDES[cle][index]
    return {"cle": cle, "index": index, "commande": commande, "code": osascript(script_terminal(commande))}


def origine_ok(h):
    """Host et Origin (si présente) doivent être 127.0.0.1:8765 ou localhost:8765."""
    hote = h.headers.get("Host", "")
    orig = h.headers.get("Origin")
    return hote in ORIGINES and (orig is None or urllib.parse.urlsplit(orig).netloc in ORIGINES)


# Carte -> phase(s) : une carte peut couvrir plusieurs phases ; chaque phase a son notebook.
PHASES_CARTE = {
    "brancher": ["2"], "decouper": ["2"], "repondre": ["3"], "garde-fous": ["1", "3"], "version": ["1", "3"],
    "cockpit": ["3b"], "rejouer": ["0", "1", "2", "3", "3b", "6"], "explicabilite": ["4"], "migration": ["6"],
}
NOTEBOOKS = R / "notebooks"
COLAB = "https://colab.research.google.com/github/bernyforce/process-assistant/blob/main/notebooks/"


ORDRE_PHASES = ["0", "1", "2", "3", "3b", "4", "5", "6"]


def titre_phase(p):
    """Nom court de la phase, lu dans le titre de docs/phases/phase-N.md. Chaîne vide si absent."""
    try:
        l = (R / "docs" / "phases" / f"phase-{p}.md").read_text(encoding="utf-8").splitlines()[0]
        return l.split(":", 1)[1].strip() if ":" in l else ""
    except (OSError, IndexError):
        return ""


def lien_notebook(nom):
    """Lien local (servi en lecture seule par /visite/notebook/) et lien Colab vers le même chemin sur main."""
    p = nom.replace("phase-", "")
    return {"nom": nom, "phase": p, "titre": titre_phase(p),
            "local": f"/visite/notebook/{nom}.ipynb", "colab": f"{COLAB}{nom}.ipynb"}


# Cartes sans numéro à deux chiffres : P4 et P6 lisent les briques 08 et 09.
VIDEO_CARTE = {"P4": "08", "P6": "09"}
VIDEO_COMPLETE = "process-assistant-complet.mp4"


def video_complete():
    f = VIDEOS / VIDEO_COMPLETE
    return f if f.is_file() else None


def video(num):
    """Chemin de la vidéo d'une brique : -anime.mp4 d'abord, sinon .mp4. None si absente."""
    num = VIDEO_CARTE.get(num, num)
    if not re.fullmatch(r"\d\d", num) or not VIDEOS.is_dir():
        return None
    tous = sorted(VIDEOS.glob(f"brique-{num}-*.mp4"))
    anime = [f for f in tous if f.name.endswith("-anime.mp4")]
    return (anime or tous or [None])[0]


# Vidéos concrètes des phases : recherche par motif phase-<NN>-*-demo.mp4, jamais de nom en dur.
PHASE_CARTE = {"03": "3", "06": "3b", "P4": "4", "P6": "6"}


def video_phase(p):
    """Vidéo de démo d'une phase (p dans ORDRE_PHASES). None si absente ou phase inconnue."""
    if p not in ORDRE_PHASES or not VIDEOS.is_dir():
        return None
    nn = p[:-1].zfill(2) + "b" if p.endswith("b") else p.zfill(2)
    return (sorted(VIDEOS.glob(f"phase-{nn}-*-demo.mp4")) or [None])[0]


def video_phases_complet():
    if not VIDEOS.is_dir():
        return None
    return (sorted(VIDEOS.glob("phases-complet*-demo.mp4")) or [None])[0]


def phases_videos():
    """Section « Vidéos des phases » : 0, 1, 2, 3, 3b, 4, 5, 6 puis la complète. video None si absente."""
    l = [{"phase": p, "titre": titre_phase(p), "video": f"/visite/video/phase-{p}" if video_phase(p) else None}
         for p in ORDRE_PHASES]
    return l + [{"phase": "complet", "titre": "Toutes les phases",
                 "video": "/visite/video/phases-complet" if video_phases_complet() else None}]


def _videos(n):
    """(vidéo affichée, ancienne vidéo) d'une carte : la démo de phase remplace l'animée si elle existe."""
    if n == "C":
        ancienne = "/visite/video/complet" if video_complete() else None
        neuve = "/visite/video/phases-complet" if video_phases_complet() else None
    else:
        ancienne = f"/visite/video/{VIDEO_CARTE.get(n, n)}" if video(n) else None
        p = PHASE_CARTE.get(n)
        neuve = f"/visite/video/phase-{p}" if p and video_phase(p) else None
    return (neuve, ancienne) if neuve else (ancienne, None)


def cartes():
    return [{"num": n, "cle": c, "titre": t, "texte": x, "question": q,
             "essayer": "/?q=" + urllib.parse.quote(q), "commandes": COMMANDES[c], "ttyd": TTYD_PORT, "terminal": terminal.base(),
             "video": _videos(n)[0], "ancienne": _videos(n)[1],
             "phases": PHASES_CARTE[c], "notebooks": [lien_notebook(f"phase-{p}") for p in sorted(PHASES_CARTE[c], key=ORDRE_PHASES.index)]}
            for n, c, t, x, q in CARTES] + [
        {"num": "C", "cle": "complet", "titre": "Essayer le projet complet",
         "texte": "Une seule commande rejoue toutes les phases dans l'ordre, comme la vidéo complète.",
         "question": "", "essayer": "/", "commandes": COMMANDES["complet"], "ttyd": TTYD_PORT, "terminal": terminal.base(),
         "video": _videos("C")[0], "ancienne": _videos("C")[1], "phases": [],
         "notebooks": [{"nom": "process-assistant", "phase": "0 à 6", "titre": "Toutes les phases",
                        "local": "/visite/notebook/process-assistant.ipynb", "colab": f"{COLAB}process-assistant.ipynb"}]}]


def tester(cle, timeout=600):
    """Lance la commande de la liste blanche pour cette clé. KeyError si la clé est inconnue."""
    cmd = LISTE_BLANCHE[cle]
    try:
        p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "PYTHONPATH": str(R), "PYTHONDONTWRITEBYTECODE": "1"})
        code, sortie = p.returncode, (p.stdout + p.stderr)[-4000:]
    except subprocess.TimeoutExpired:
        code, sortie = -1, "délai dépassé"
    return {"cle": cle, "commande": " ".join(Path(a).name if a == PY else a for a in cmd),
            "code": code, "verdict": "PASS" if code == 0 else "FAIL", "sortie": sortie}


TYPES = {"html": "text/html; charset=utf-8", "css": "text/css; charset=utf-8", "js": "application/javascript"}


def get(h, chemin):
    """Traite un GET /visite... Renvoie True si la route est connue."""
    if chemin in ("/visite", "/visite/"):
        h._rendre((STATIC / "html" / "visite.html").read_bytes(), type_=TYPES["html"])
        return True
    m = re.fullmatch(r"/visite/(css|js)/([a-z-]+\.(?:css|js))", chemin)
    if m and (STATIC / m.group(1) / m.group(2)).is_file():
        h._rendre((STATIC / m.group(1) / m.group(2)).read_bytes(), type_=TYPES[m.group(1)])
        return True
    if chemin == "/visite/cartes.json":  # porte le jeton ttyd : Host étranger (rebinding DNS) refusé
        if not origine_ok(h):
            h._rendre(json.dumps({"erreur": "origine refusée"}), 403, type_="application/json")
            return True
        h._rendre(json.dumps(cartes(), ensure_ascii=False), type_="application/json")
        return True
    if chemin == "/visite/phases.json":
        h._rendre(json.dumps(phases_videos(), ensure_ascii=False), type_="application/json")
        return True
    m = re.fullmatch(r"/visite/notebook/((?:phase-(?:0|1|2|3|3b|4|5|6))|process-assistant)\.ipynb", chemin)
    if m:  # nom validé par l'expression : aucun autre fichier ne peut être lu
        f = NOTEBOOKS / f"{m.group(1)}.ipynb"
        if f.is_file():
            h._rendre(f.read_bytes(), type_="application/json; charset=utf-8")
        else:
            h._rendre("notebook absent", 404, "text/plain; charset=utf-8")
        return True
    m = re.fullmatch(r"/visite/video/(\d\d|complet|phases-complet|phase-(?:0|1|2|3|3b|4|5|6))", chemin)
    if m:
        g = m.group(1)
        f = (video_complete() if g == "complet" else video_phases_complet() if g == "phases-complet"
             else video_phase(g[6:]) if g.startswith("phase-") else video(g))
        if not f:
            h._rendre("vidéo absente", 404, "text/plain; charset=utf-8")
        else:
            envoyer_video(h, f)
        return True
    return False


def envoyer_video(h, f):
    """Envoi en lecture seule avec prise en charge de Range (nécessaire au lecteur HTML5)."""
    taille = f.stat().st_size
    debut, fin, code = 0, taille - 1, 200
    m = re.fullmatch(r"bytes=(\d*)-(\d*)", h.headers.get("Range", "") or "")
    if m and (m.group(1) or m.group(2)):
        if m.group(1):
            debut = int(m.group(1))
            fin = min(int(m.group(2)), taille - 1) if m.group(2) else taille - 1
        else:
            debut = max(0, taille - int(m.group(2)))
        code = 206
    h.send_response(code)
    h.send_header("Content-Type", "video/mp4")
    h.send_header("Accept-Ranges", "bytes")
    h.send_header("Content-Length", str(fin - debut + 1))
    if code == 206:
        h.send_header("Content-Range", f"bytes {debut}-{fin}/{taille}")
    h.end_headers()
    with open(f, "rb") as src:
        src.seek(debut)
        reste = fin - debut + 1
        try:
            while reste > 0:
                bloc = src.read(min(65536, reste))
                if not bloc:
                    break
                h.wfile.write(bloc)
                reste -= len(bloc)
        except (BrokenPipeError, ConnectionResetError):
            pass


def post(h, chemin, params):
    """POST /visite/tester avec cle=<clé>. Clé hors liste blanche : 400.
    POST /visite/terminal avec cle et i : Origin/Host étrangers 403, clé ou index inconnus 400."""
    if chemin == "/visite/terminal":
        if not origine_ok(h):
            h._rendre(json.dumps({"erreur": "origine refusée"}, ensure_ascii=False), 403, "application/json")
            return True
        cle, i = params.get("cle", ""), params.get("i", "0")
        if cle not in COMMANDES or not i.isdigit() or int(i) >= len(COMMANDES[cle]):
            h._rendre(json.dumps({"erreur": "clé ou index inconnu"}, ensure_ascii=False), 400, "application/json")
        else:
            h._rendre(json.dumps(ouvrir_terminal(cle, int(i)), ensure_ascii=False), type_="application/json")
        return True
    if chemin != "/visite/tester":
        return False
    cle = params.get("cle", "")
    if cle not in LISTE_BLANCHE:
        h._rendre(json.dumps({"erreur": "clé hors liste blanche"}, ensure_ascii=False), 400, "application/json")
    else:
        h._rendre(json.dumps(tester(cle), ensure_ascii=False), type_="application/json")
    return True
