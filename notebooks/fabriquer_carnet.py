#!/usr/bin/env python3
"""Fabrique tous les notebooks : un par phase (phase-0 ... phase-6, avec phase-3b) et le complet process-assistant.ipynb.
Usage : .venv/bin/python notebooks/fabriquer_carnet.py
Aucune édition à la main du JSON : on change ce fichier, puis on relance.
Chaque notebook suit le même ordre : but, schéma, vrai code (inspect.getsource), exécution, contrôle PASS/FAIL, pistes."""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
GITHUB = "bernyforce/process-assistant"
COLAB = f"https://colab.research.google.com/github/{GITHUB}/blob/main/notebooks/"
ORDRE = ["0", "1", "2", "3", "3b", "4", "5", "6"]


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(keepends=True)}


def code(t):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": t.strip("\n").splitlines(keepends=True)}


# ---------- cellule de préparation, commune à tous les notebooks ----------
PREPARATION = r'''
# Préparation : détecte Colab ou local, trouve le dépôt et définit de petits outils communs.
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, inspect
from pathlib import Path

SUR_COLAB = "google.colab" in sys.modules
BESOIN_MODELES = __BESOIN__          # embeddings bge-m3 (et modèle de réponse pour la phase 3)
if SUR_COLAB:
    DEPOT = Path("/content/process-assistant")
    if not DEPOT.exists():
        subprocess.run(["git", "clone", "-q", "https://github.com/__GITHUB__.git", str(DEPOT)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", str(DEPOT / "requirements.txt")], check=True)
    subprocess.run("apt-get -qq update >/dev/null; apt-get -qq install -y tesseract-ocr tesseract-ocr-fra poppler-utils libreoffice-writer ffmpeg >/dev/null",
                   shell=True)
    if BESOIN_MODELES:
        subprocess.run("command -v ollama >/dev/null || (curl -fsSL https://ollama.com/install.sh | sh >/dev/null); "
                       "(nohup ollama serve >/content/ollama.log 2>&1 &); sleep 5; ollama pull bge-m3 >/dev/null; ollama pull qwen2.5:7b >/dev/null",
                       shell=True)
        # Sur Colab, le gros modèle de réponse ne tient pas : copie de modeles.yaml qui pointe vers Ollama.
        import yaml
        m = yaml.safe_load((DEPOT / "modeles.yaml").read_text(encoding="utf-8"))
        m["reponse"].update(base_url="http://127.0.0.1:11434/v1", modele="qwen2.5:7b")
        Path("/content/modeles-colab.yaml").write_text(yaml.safe_dump(m, allow_unicode=True), encoding="utf-8")
        os.environ["RAG_MODELES"] = "/content/modeles-colab.yaml"
else:
    DEPOT = Path.cwd().resolve()
    while not (DEPOT / "rag.sh").exists() and DEPOT != DEPOT.parent:
        DEPOT = DEPOT.parent
os.chdir(DEPOT)
sys.path.insert(0, str(DEPOT))
CORPUS = DEPOT / "corpus-fictif" / "SharePoint"     # documents inventés seulement
VERDICTS = []


def montrer(*objets):
    """Affiche le vrai code depuis le dépôt (jamais recopié : il reste à jour)."""
    for o in objets:
        print(f"# ---- {inspect.getsourcefile(o).replace(str(DEPOT) + '/', '')} : {o.__name__}")
        print(inspect.getsource(o))


def charger(chemin):
    """Importe un script du dépôt (outils/, docs/video/) comme un module."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(Path(chemin).stem, DEPOT / chemin)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def index_temporaire():
    """Dossier de travail jetable : l'index et dossiers.yaml n'écrasent jamais ceux du dépôt."""
    t = Path(tempfile.mkdtemp(prefix="nb-rag-"))
    os.environ["RAG_DATA"], os.environ["RAG_DOSSIERS"] = str(t / "data"), str(t / "dossiers.yaml")
    return t


def rag(*args):
    """Lance une commande du RAG dans ce processus et rend (code, lignes JSON imprimées)."""
    from rag import cli
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        c = cli.main(list(args))
    lignes = [json.loads(l) for l in tampon.getvalue().splitlines() if l.startswith("{")]
    return c, lignes


def controle(phase, criteres):
    """criteres = {nom: booléen}. Affiche chaque critère, puis PASS ou FAIL pour la phase."""
    for nom, ok in criteres.items():
        print(("  oui  " if ok else "  NON  ") + nom)
    v = "PASS" if all(criteres.values()) else "FAIL"
    VERDICTS.append((phase, v))
    print(f"Phase {phase} : {v}")


print("Colab" if SUR_COLAB else "local", "| dépôt :", DEPOT, "| python :", sys.executable)
'''

# ---------- une entrée par phase ----------
# but (3 phrases), schéma, code à montrer, exécution, contrôle, pistes. modeles = besoin d'Ollama/LLM.
PHASES = {
"0": dict(titre="Corpus fictif et jeu d'or", modeles=False,
 but="Je fabrique des documents SharePoint inventés pour une entreprise fictive, Maplewood Auto Recycling. "
     "Il y a des PDF, un PDF scanné, un Word et une image, en anglais et en français. "
     "J'écris aussi un jeu d'or de 46 questions avec la bonne réponse, le bon fichier et la bonne page.",
 schema="""
DOCS (liste Python dans gen_corpus.py)
   │  Word direct ─────────────┐
   │  Word → LibreOffice → PDF ├──► corpus-fictif/SharePoint/ (9 fichiers)
   │  image bruitée → JPG/PDF ─┘
   ▼
preuves/phase-0/jeu-or.csv  (46 questions : texte, version, clarification, hors_corpus)
""",
 montrer="""
gen = charger("outils/gen_corpus.py")
montrer(gen.main)
print("Exemple d'en-tête de version :", gen.DOCS[0][4])
""",
 executer="""
# Je régénère le corpus dans un dossier jetable (le vrai corpus n'est jamais touché).
import csv
sortie = Path(tempfile.mkdtemp(prefix="nb-corpus-")) / "c"
if shutil.which("soffice"):
    r = subprocess.run([sys.executable, "outils/gen_corpus.py", str(sortie)], capture_output=True, text=True)
    print(r.stdout.strip()[-200:])
else:
    print("LibreOffice absent : je compte le corpus déjà présent dans le dépôt.")
    sortie = CORPUS
fichiers = sorted(f for f in sortie.rglob("*") if f.is_file())
for f in fichiers:
    print(" ", f.relative_to(sortie))
jeu = list(csv.DictReader(open("preuves/phase-0/jeu-or.csv", encoding="utf-8")))
categories = {k: sum(1 for l in jeu if l["categorie"] == k) for k in ("texte", "version", "clarification", "hors_corpus")}
print("questions :", len(jeu), categories)
""",
 controle="""
texte_brut = (Path("outils/gen_corpus.py").read_text(encoding="utf-8") + Path("preuves/phase-0/jeu-or.csv").read_text(encoding="utf-8")).lower()
controle("0", {
    "9 fichiers produits": len(fichiers) == 9,
    "formats PDF, Word et JPG": sorted({f.suffix for f in fichiers}) == [".docx", ".jpg", ".pdf"],
    "jeu d'or d'au moins 40 questions": len(jeu) >= 40,
    "les 4 catégories sont présentes": all(categories.values()),
    "aucun nom d'entreprise réelle": not any(m in texte_brut for m in ("kenny", "u-pull", "upull")),
})
""",
 pistes=["Ajouter un document PowerPoint (.pptx) : le RAG le lit déjà, mais le corpus n'en a aucun.",
         "Ajouter des questions piégées où deux documents se contredisent sans en-tête de date.",
         "Fixer la graine du bruit des scans dans un test pour que deux générations donnent le même SHA-256."]),

"1": dict(titre="Module plan et tests", modeles=False,
 but="J'ajoute au RAG un module qui transforme un objectif en plan numéroté. "
     "Il choisit la version Odoo ou NKS selon la date, et demande la province quand la procédure en dépend. "
     "Des tests unitaires vérifient ces règles sans aucun modèle de langue.",
 schema="""
question ──► date_question ──► jour (AAAA-MM-JJ)
passages ──► filtrer_version(jour) ──► seulement les documents en vigueur
         ──► clarification ? ──► « Québec ou Ontario ? »
         ──► sinon construire le plan (phase 3)
""",
 montrer="""
from rag import plan
montrer(plan.date_question, plan.en_vigueur, plan.filtrer_version, plan.clarification)
""",
 executer="""
# Je rejoue les règles sur les vrais textes du corpus fictif, sans index ni modèle.
from rag import plan
gen = charger("outils/gen_corpus.py")
ext = {"pdf": "pdf", "pdf-scan": "pdf", "docx": "docx", "jpg": "jpg"}
passages, entetes = [], {}
for dossier, nom, fmt, titre, entete, pages in gen.DOCS:
    rel = f"{dossier}/{nom}.{ext[fmt]}"
    m = plan._ENTETE.search(entete)
    entetes[rel] = m and {"systeme": m.group(1).strip(), "debut": m.group(2), "fin": m.group(3)}
    for i, lignes in enumerate(pages, start=1):
        passages.append({"collection": "demo", "relatif": rel, "page": i, "texte": "\\n".join(lignes)})
lire = lambda col, rel: entetes.get(rel)
caisse = [p for p in passages if "cash" in p["texte"].lower()]
avant = {p["relatif"] for p in plan.filtrer_version(caisse, "2026-12-10", lire)}
apres = {p["relatif"] for p in plan.filtrer_version(caisse, "2027-04-15", lire)}
print("caisse le 2026-12-10 :", avant)
print("caisse le 2027-04-15 :", apres)
q = "Which tax forms does a new hire fill?"
clar = plan.clarification(q, [p for p in passages if "province" in p["texte"].lower()])
print("clarification :", clar)
print("avec la province :", plan.clarification(q + " in Quebec", passages))
tests = subprocess.run([sys.executable, "-m", "unittest", "tests.test_plan"], capture_output=True, text=True)
print(tests.stderr.strip().splitlines()[-1])
""",
 controle="""
controle("1", {
    "la version change entre décembre 2026 et avril 2027": bool(avant) and bool(apres) and avant != apres,
    "question de province posée quand elle manque": bool(clar),
    "pas de question quand la province est donnée": plan.clarification(q + " in Quebec", passages) is None,
    "tests.test_plan code 0": tests.returncode == 0,
})
""",
 pistes=["Lire la province dans un profil utilisateur pour ne plus la demander à chaque fois.",
         "Remplacer la liste fixe PROVINCES par un fichier de réglage, pour ajouter une province sans toucher au code.",
         "Ajouter un test qui couvre une date exactement égale à la date de fin d'une version."]),

"2": dict(titre="Brancher le dossier SharePoint", modeles=True,
 but="Je branche un dossier avec une seule commande, puis je l'indexe. "
     "Chaque page devient des passages avec une empreinte numérique calculée en local par bge-m3. "
     "Une seconde mise à jour ne retraite rien si aucun fichier n'a changé.",
 schema="""
rag connect <dossier> ──► dossiers.yaml
rag update ──► parcourir (statut par fichier, SHA-256)
            ──► extraction (PDF, Word, OCR des images)
            ──► decouper (passages « [fichier, page n] »)
            ──► embeddings bge-m3 ──► index.db (SQLite)
""",
 montrer="""
from rag import cli, ingestion, decoupage
montrer(cli.cmd_connect, ingestion.parcourir, decoupage.decouper, cli._maj_collection)
""",
 executer="""
travail = index_temporaire()          # index jetable, le data/ du dépôt reste intact
c1, connecte = rag("connect", str(CORPUS))
c2, premier = rag("update")
c3, second = rag("update")
print("connect :", connecte)
print("1re mise à jour :", premier)
print("2e mise à jour  :", second)
n_fichiers = sum(1 for f in CORPUS.rglob("*") if f.is_file())
""",
 controle="""
controle("2", {
    "connect et update en code 0": (c1, c2, c3) == (0, 0, 0),
    "tous les fichiers du corpus pris en charge": sum(s["pris_en_charge"] for s in premier) == n_fichiers,
    "aucun fichier illisible": all(s["illisibles"] == 0 for s in premier),
    "au moins 14 passages (toutes les pages)": sum(s["passages"] for s in premier) >= 14,
    "2e mise à jour : 0 fichier retraité": bool(second) and all(s["traites"] == 0 for s in second),
})
""",
 pistes=["Paralléliser l'OCR des images : c'est l'étape la plus lente sur une machine sans GPU.",
         "Surveiller le dossier (watchdog) pour lancer update tout seul à chaque changement.",
         "Stocker la date de modification SharePoint pour expliquer à l'utilisateur pourquoi un fichier a été retraité."]),

"3": dict(titre="Plans sourcés et mesure", modeles=True,
 but="Je pose une question et le RAG rend un plan numéroté dont chaque étape cite le fichier et la page. "
     "S'il manque une information, il demande une précision ; si la question sort des documents, il refuse. "
     "La mesure sur les 46 questions du jeu d'or vérifie la fidélité, les citations, les refus et la version.",
 schema="""
question ─► recherche (cosinus) ─► filtrer_version ─► construire
                                                     ├─ cosinus < seuil  ─► refus
                                                     ├─ province manque  ─► clarification
                                                     └─ sinon modèle     ─► « 1. ... [n] » ─► [n] → fichier, page
jeu d'or ─► evaluer.py ─► metriques.json (fidélité, citations exactes, refus, clarification, version)
""",
 montrer="""
from rag import plan
ev = charger("outils/evaluer.py")
montrer(plan.construire, plan.planifier, ev.citation_exacte)
""",
 executer="""
import time
from rag import config, plan
travail = index_temporaire()
rag("connect", str(CORPUS)); rag("update")
reg = config.reglages()
t0 = time.time()
r_plan = plan.planifier("How do I close the cash register?", reg, date="2027-04-15")
print(f"PLAN ({time.time() - t0:.0f} s) :\\n", r_plan["texte"])
print("sources :", [(s["fichier"], s["page"], s.get("systeme")) for s in r_plan["sources"]])
r_clar = plan.planifier("Which tax forms does a new hire fill?", reg)
print("\\nCLARIFICATION :", r_clar["texte"])
r_refus = plan.planifier("What is the vacation policy for managers?", reg)
print("REFUS :", r_refus["texte"])
mesure = json.load(open("preuves/phase-3/metriques.json"))
print("\\nmesure officielle (preuves/phase-3/metriques.json) :", {k: mesure[k] for k in ("fidelite", "citations_exactes", "refus", "clarification", "mauvaise_version")})
""",
 controle="""
controle("3", {
    "plan numéroté avec au moins une étape": len(r_plan["etapes"]) >= 1,
    "chaque source a un fichier et une page": all(s["fichier"] and s["page"] for s in r_plan["sources"]),
    "avril 2027 : la source citée est la procédure NKS": any("NKS" in (s.get("systeme") or "") for s in r_plan["sources"]),
    "question de province : clarification": r_clar["clarification"] is True,
    "question hors corpus : refus": r_refus["refus"] is True,
    "mesure : fidélité >= 0,90 et citations >= 0,95": mesure["fidelite"] >= 0.90 and mesure["citations_exactes"] >= 0.95,
    "mesure : 0 mauvaise version": mesure["mauvaise_version"] == 0,
})
""",
 pistes=["Activer le reranker (bloc reranker de modeles.yaml) et mesurer s'il améliore les citations exactes.",
         "Faire vérifier par le code que chaque étape cite au moins un [n], et redemander au modèle sinon.",
         "Rejouer evaluer.py avec un second juge pour estimer l'écart entre juges."]),

"3b": dict(titre="Cockpit et page des modèles", modeles=False,
 but="Je pose une question dans une page web locale au lieu du terminal. "
     "Un onglet montre l'état des modèles et permet d'en changer en réécrivant une seule ligne de modeles.yaml. "
     "Chaque bascule est sauvegardée avant et notée dans un journal.",
 schema="""
navigateur ─► http://127.0.0.1:8765/ ─► page() (HTMX)
              ├─ /fragment/question ─► module plan
              ├─ /fragment/modeles  ─► etat_role (répond ? mémoire ?)
              └─ /etat.json
bascule ─► basculer(role, modele) ─► .backups/ + modeles.yaml + journal-modeles.jsonl
""",
 montrer="""
from rag import cockpit
montrer(cockpit.page, cockpit.basculer)
""",
 executer="""
import socket, time, urllib.request
from rag import cockpit, config
# 1) le serveur, dans un sous-processus sur un port libre
with socket.socket() as s:
    s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
srv = subprocess.Popen([sys.executable, "-m", "rag.cli", "serve", "--port", str(port)],
                       env={**os.environ, "PYTHONPATH": str(DEPOT)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(50):
    try:
        code_page = urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2).status; break
    except Exception:
        time.sleep(0.2)
etat = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/etat.json", timeout=30))
srv.terminate(); srv.wait()
print("page :", code_page)
for e in etat:
    print(" ", e["role"], e["modele"], "répond" if e["repond"] else "ne répond pas")
# 2) une bascule sur une COPIE de modeles.yaml (le fichier du dépôt n'est pas touché)
travail = index_temporaire()
copie = travail / "modeles.yaml"; shutil.copy(DEPOT / "modeles.yaml", copie)
ancien = os.environ.get("RAG_MODELES"); os.environ["RAG_MODELES"] = str(copie)
sauvegarde = cockpit.basculer("reponse", "modele-de-demo", qui="notebook")
apres = config.modeles()["reponse"]["modele"]
journal = cockpit.evenements()
os.environ.pop("RAG_MODELES") if ancien is None else os.environ.update(RAG_MODELES=ancien)
print("après bascule :", apres, "| sauvegarde :", Path(sauvegarde).name, "| journal :", journal[-1] if journal else None)
""",
 controle="""
controle("3b", {
    "page du cockpit : HTTP 200": code_page == 200,
    "etat.json liste les rôles": {"reponse", "embeddings"} <= {e["role"] for e in etat},
    "bascule appliquée sur la copie": apres == "modele-de-demo",
    "sauvegarde écrite avant": Path(sauvegarde).exists(),
    "modeles.yaml du dépôt inchangé": "modele-de-demo" not in (DEPOT / "modeles.yaml").read_text(encoding="utf-8"),
})
""",
 pistes=["Afficher dans l'onglet Modèles le temps de réponse moyen de chaque rôle.",
         "Ajouter un bouton « revenir à la version précédente » qui lit la dernière sauvegarde de .backups/.",
         "Protéger le cockpit par un jeton local si on l'ouvre un jour à un autre poste que 127.0.0.1."]),

"4": dict(titre="Explicabilité", modeles=False,
 but="J'écris une documentation qui montre le code qui décide, extrait du vrai fichier au moment de la génération. "
     "Les extraits ne peuvent donc pas dériver du code. "
     "Un contrôle vérifie que la carte des fichiers suit git, que les extraits sont identiques au code et que les liens marchent.",
 schema="""
outils/docs_pa.py ─► fonction(chemin, nom) (ast) ─► extrait exact
                  ─► docs/phases/phase-N.md + .html, docs/carte-fichiers
docs_pa.py --verif ─► carte = git ls-files ? extraits = code ? liens valides ? ─► PASS / FAIL
""",
 montrer="""
dp = charger("outils/docs_pa.py")
montrer(dp.fonction, dp.suivis)
""",
 executer="""
verif = subprocess.run([sys.executable, "outils/docs_pa.py", "--verif"], capture_output=True, text=True)
print("code", verif.returncode)
print((verif.stdout + verif.stderr).strip()[-800:])
""",
 controle="""
controle("4", {
    "docs_pa.py --verif code 0": verif.returncode == 0,
    "la vérification annonce VERDICT PASS": "VERDICT PASS" in verif.stdout,
})
""",
 pistes=["Lancer docs_pa.py --verif dans un hook pre-commit pour bloquer une doc périmée.",
         "Générer aussi un schéma des appels entre modules à partir de l'ast.",
         "Relier chaque extrait de code à sa cellule de notebook pour passer de la doc à l'exécution en un clic."]),

"5": dict(titre="Vidéo débutant", modeles=False,
 but="Je monte une vidéo courte qui montre chaque phase avec de vraies captures. "
     "Tout part d'un seul fichier, script.md, qui décrit les scènes, la narration et la preuve de chaque scène. "
     "Des contrôles automatiques vérifient la durée, le format, les chapitres et les sous-titres.",
 schema="""
docs/video/script.md ─► lire_script() ─► scènes
   ├─ audio (voix)  ├─ images (captures)  └─ assembler (ffmpeg)
   ▼
docs/video/process-assistant.mp4 ─► controles ─► preuves/phase-5/controles.json
""",
 montrer="""
mt = charger("docs/video/montage.py")
montrer(mt.lire_script)
""",
 executer="""
# Le montage complet demande la voix clonée locale : je rejoue la lecture du script et je mesure la vidéo livrée.
scenes = mt.lire_script()
for s in scenes:
    print(f"  scène {s['n']} : {s['titre']}")
video = DEPOT / "docs/video/process-assistant.mp4"
duree = None
if shutil.which("ffprobe") and video.exists():
    duree = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                                 capture_output=True, text=True).stdout.strip())
print("durée mesurée :", duree, "s")
ctl = json.load(open("preuves/phase-5/controles.json"))
print("contrôles enregistrés :", {k: ctl[k] for k in ("duree_s", "codec_video", "resolution", "chapitres")})
""",
 controle="""
controle("5", {
    "script : 9 scènes": len(scenes) == 9,
    "vidéo présente": video.exists(),
    "durée entre 180 et 600 s": duree is None or 180 <= duree <= 600,
    "h264 1920x1080 et sous-titres (contrôles enregistrés)": ctl["h264_1920x1080"] and ctl["piste_sous_titres"],
})
""",
 pistes=["Rendre la voix remplaçable par une synthèse libre pour que n'importe qui puisse refaire le montage.",
         "Comparer automatiquement chaque capture de la vidéo à la sortie réelle de la commande qu'elle montre.",
         "Produire une version courte de 60 secondes pour un superviseur pressé."]),

"6": dict(titre="Migration rejouée", modeles=True,
 but="Je prouve que l'index se déplace d'une machine à une autre. "
     "L'export met la configuration et l'index dans une archive signée par un manifeste SHA-256. "
     "L'import vérifie chaque fichier, corrige les chemins, et gitleaks confirme qu'aucun secret ne part.",
 schema="""
machine A : rag export rag.tar.gz ─► MANIFEST.json (SHA-256 de chaque fichier)
                    │ transport
machine B : rag import rag.tar.gz --remap A=B ─► vérifie SHA ─► config + index + dossiers.yaml
gitleaks detect ─► 0 fuite
""",
 montrer="""
from rag import cli
rj = charger("outils/rejouer.py")
montrer(cli.cmd_export, cli.cmd_import, rj.p6)
""",
 executer="""
import sqlite3
from rag import config
# machine A : index jetable du corpus fictif, puis export
a = index_temporaire()
rag("connect", str(CORPUS)); rag("update")
archive = a / "rag.tar.gz"
c_exp, exp = rag("export", str(archive))
coll_a = next((a / "data" / "collections").iterdir())
# machine B : autre dossier, config et modèles copiés à part (rien du dépôt n'est écrasé)
b = Path(tempfile.mkdtemp(prefix="nb-machine-b-"))
os.environ.update(RAG_DATA=str(b / "data"), RAG_DOSSIERS=str(b / "dossiers.yaml"),
                  RAG_CONFIG=str(b / "config.yaml"), RAG_MODELES=str(b / "modeles.yaml"))
try:
    c_imp, imp = rag("import", str(archive), "--remap", f"{CORPUS.parent}=/autre/machine/corpus")
finally:
    os.environ.pop("RAG_CONFIG"); os.environ.pop("RAG_MODELES")
    if SUR_COLAB and BESOIN_MODELES:
        os.environ["RAG_MODELES"] = "/content/modeles-colab.yaml"
compte = lambda d: sqlite3.connect(str(d / "index.db")).execute("SELECT count(*) FROM passages").fetchone()[0]
n_a, n_b = compte(coll_a), compte(b / "data" / "collections" / coll_a.name)
chemin_b = (b / "dossiers.yaml").read_text(encoding="utf-8")
print("export :", exp, "| import :", imp)
print("passages A =", n_a, "| passages B =", n_b)
fuite = subprocess.run(["gitleaks", "detect", "--source", ".", "--redact", "--no-banner", "--config", "outils/gitleaks.toml"],
                       capture_output=True, text=True) if shutil.which("gitleaks") else None
print("gitleaks :", "absent" if fuite is None else (fuite.stdout + fuite.stderr).strip()[-120:])
""",
 controle="""
controle("6", {
    "export et import en code 0": c_exp == 0 and c_imp == 0,
    "manifeste vérifié à l'import": imp and imp[0]["fichiers_verifies"] == exp[0]["fichiers"],
    "même nombre de passages sur B": n_a == n_b > 0,
    "chemin réécrit par --remap": "/autre/machine/corpus" in chemin_b,
    "gitleaks : 0 fuite (ou absent)": fuite is None or fuite.returncode == 0,
})
""",
 pistes=["Chiffrer l'archive d'export avec une clé tirée du coffre, pour un transport hors du réseau local.",
         "Ajouter au manifeste la version du modèle d'embeddings et refuser l'import si elle diffère.",
         "Rejouer la migration chaque semaine dans un dossier neuf par un cron, et garder le JSON du rejeu."]),
}


def badge(nom):
    return f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB}{nom})"


def cellules_phase(n, p, niveau="#"):
    pistes = "\n".join(f"{i}. {x}" for i, x in enumerate(p["pistes"], start=1))
    return [
        md(f"{niveau} Phase {n} : {p['titre']}\n\n**But.** {p['but']}\n\n"
           f"Page de la phase : `docs/phases/phase-{n}.md` · notebook seul : `notebooks/phase-{n}.ipynb`"),
        md(f"{niveau}# Schéma du flux\n\n```text\n{p['schema'].strip()}\n```"),
        md(f"{niveau}# Le vrai code\n\nAffiché depuis le dépôt avec `inspect.getsource` : il n'est jamais recopié ici."),
        code(p["montrer"]),
        md(f"{niveau}# Exécution sur le corpus fictif"),
        code(p["executer"]),
        md(f"{niveau}# Contrôle"),
        code(p["controle"]),
        md(f"{niveau}# Comment l'améliorer\n\n{pistes}"),
    ]


def preparation(besoin):
    return code(PREPARATION.replace("__BESOIN__", str(besoin)).replace("__GITHUB__", GITHUB))


def ecrire(nom, cellules):
    for i, c in enumerate(cellules):
        c["id"] = f"c{i:02d}"
    nb = {"nbformat": 4, "nbformat_minor": 5, "cells": cellules,
          "metadata": {"colab": {"provenance": []},
                       "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}}}
    (ICI / nom).write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{nom} : {len(cellules)} cellules")


def main():
    for n in ORDRE:
        p = PHASES[n]
        tete = md(f"# Process Assistant · phase {n} : {p['titre']}\n\n{badge(f'phase-{n}.ipynb')}\n\n"
                  "La première cellule détecte Colab ou local. En local, lancez Jupyter avec le `.venv` du dépôt. "
                  "Documents inventés seulement (entreprise fictive Maplewood Auto Recycling).")
        ecrire(f"phase-{n}.ipynb", [tete, preparation(p["modeles"])] + cellules_phase(n, p))
    cells = [md("# Process Assistant : les 8 phases dans un seul notebook\n\n" + badge("process-assistant.ipynb") + "\n\n"
                "Le Process Assistant transforme un objectif (« comment fermer la caisse ? ») en plan numéroté. "
                "Chaque étape cite le fichier et la page du document d'où elle vient.\n\n"
                "Les phases s'enchaînent dans l'ordre 0, 1, 2, 3, 3b, 4, 5, 6, chacune avec la même structure : "
                "but, schéma, vrai code, exécution, contrôle, pistes. Documents inventés seulement."),
             preparation(True)]
    for n in ORDRE:
        cells += cellules_phase(n, PHASES[n], niveau="##")
    cells += [md("## Bilan"), code("""
for ph, v in VERDICTS:
    print(f"phase {ph:>2} : {v}")
print("BILAN :", "PASS" if VERDICTS and all(v == "PASS" for _, v in VERDICTS) else "FAIL")
""")]
    ecrire("process-assistant.ipynb", cells)


if __name__ == "__main__":
    main()
