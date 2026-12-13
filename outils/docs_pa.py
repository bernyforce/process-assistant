#!/usr/bin/env python3
"""Génère docs/ en .md et .html (5 thèmes) : index, carte des fichiers, une page par phase et par module.
Les extraits de code sont lus dans les fichiers au moment de la génération (chemin:ligne exacts).
Usage : python3 outils/docs_pa.py         (écrit docs/)
        python3 outils/docs_pa.py --verif (contrôle : carte = git ls-files, extraits identiques au code, liens valides)"""
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docs_base import ecrire  # noqa: E402

R = Path(__file__).resolve().parent.parent
D = R / "docs"
DEPOT = "https://github.com/bernyforce/process-assistant"

ROLES = {
    "README.md": "Point d'entrée : installation, badge Colab, liens.",
    "README.html": "README en HTML 5 thèmes.",
    "AGENTS.md": "Consignes pour tout agent qui reprend le dépôt.",
    "REJOUER.md": "Pas à pas pour rejouer chaque phase avec la sortie attendue.",
    "document-cadre.md": "Document cadre (but, périmètre, rôles) : fait foi.",
    "cahier-des-charges.md": "Exigences F1 à F12 et seuils mesurables : fait foi.",
    "plan-jalons.md": "Jalons J0 à J7 du produit complet : fait foi.",
    "checklist-conformite.md": "Checklist de conformité du projet.",
    "rag.sh": "Lanceur de la CLI (connect, update, ask, serve, export).",
    "install.sh": "Installation en une commande, imprime PASS ou FAIL.",
    "rejouer.sh": "Rejeu des contrôles par phase ; branche le corpus fictif sur un clone neuf.",
    "config.yaml": "Réglages : extensions, découpage, top_k, seuil de refus, OCR.",
    "modeles.yaml": "Un bloc par rôle (réponse, embeddings, vision, reranker) : changer de modèle = changer une ligne.",
    "dossiers.example.yaml": "Modèle de dossiers.yaml (le vrai reste hors git).",
    "requirements.txt": "Dépendances Python directes.",
    "requirements.lock": "Versions exactes installées par install.sh.",
    ".gitignore": "Fichiers exclus de git (index, .venv, sauvegardes).",
    "contrats/contrats.json": "Contrats JSON entre modules (unité, résultat, réponse).",
    "rag/plan.py": "DÉTERMINANT : plan numéroté sourcé, version Odoo/NKS par date, clarification, refus.",
    "rag/cli.py": "Commandes de la CLI ; `ask --date` appelle le module plan.",
    "rag/cockpit.py": "Cockpit web HTMX : onglet Question (plan) et onglet Modèles (état, bascule).",
    "rag/recherche.py": "Recherche hybride cosinus + BM25, fusion RRF.",
    "rag/reponse.py": "Réponse citée du RAG de référence (gardée, texte de refus commun).",
    "rag/extraction.py": "Lecture PDF, Word, PowerPoint, images (OCR) en unités {fichier, page}.",
    "rag/vision.py": "OCR tesseract, puis modèle de vision si actif.",
    "rag/decoupage.py": "Découpage des pages en passages avec chevauchement.",
    "rag/index.py": "Index SQLite par collection (vecteurs + FTS5).",
    "rag/ingestion.py": "Parcours du dossier branché, statut par fichier.",
    "rag/client.py": "Seul module qui parle aux serveurs de modèles (API compatible OpenAI).",
    "rag/config.py": "Lecture des fichiers YAML et des variables RAG_*.",
    "rag/contrats.py": "Validation des contrats JSON.",
    "rag/reclassement.py": "Reclassement optionnel (reranker).",
    "rag/interface.py": "Alias vers le cockpit.",
    "rag/__init__.py": "Paquet rag.",
    "rag/README.md": "Commandes de démarrage des serveurs de modèles.",
    "rag/static/htmx.min.js": "HTMX servi en local par le cockpit.",
    "outils/gen_corpus.py": "DÉTERMINANT : fabrique le corpus SharePoint 100 % fictif.",
    "outils/evaluer.py": "DÉTERMINANT : mesure fidélité, citations, refus, clarification, version.",
    "outils/rejouer.py": "Contrôles rejouables par phase, verdict attendu.",
    "outils/captures.py": "Captures réelles (cockpit, commandes).",
    "outils/docs_pa.py": "Génère docs/ et contrôle la carte, les extraits et les liens.",
    "outils/docs_base.py": "Markdown vers HTML 5 thèmes.",
    "outils/gitleaks.toml": "Configuration gitleaks.",
    "outils/gen-init-docs.py": "Génère les documents d'initialisation MD et HTML.",
    "notebooks/fabriquer_carnet.py": "Écrit le carnet Colab.",
    "rag/apercu.py": "Cockpit : fiches des modèles (/api/modeles), plan du projet (/plan), sources pour apprendre (/apprendre).",
    "outils/controle_liens.py": "Contrôle les liens de /apprendre (200 ou 3xx), écrit preuves/apprendre/json/liens.json.",
    "notebooks/process-assistant.ipynb": "Carnet Colab (GPU T4) : installation et rejeu par phase.",
    "outils/verifier_docs.py": "Contrôle que chaque fiche de docs/ est à jour et cite chaque fichier de code.",
    "tests/test_docs_a_jour.py": "Tests : verifier_docs.py sort en 0 sur le dépôt, et en non nul quand un code est commité après sa fiche.",
}
DOSSIERS = {"tests/": "Test unitaire.", "corpus-fictif/": "Document SharePoint fictif.", "00-DIRECTION/": "Mandat, rapport ou verdict de phase.",
            "preuves/": "Preuve machine.", "docs/": "Documentation générée.", ".backups/": "Sauvegarde."}


def role(f):
    if f in ROLES:
        return ROLES[f]
    for k, v in DOSSIERS.items():
        if f.startswith(k):
            return v
    if f.endswith(".html"):
        return "Version HTML du document du même nom."
    return "Fichier du projet."


def suivis():
    out = subprocess.run(["git", "ls-files"], cwd=R, capture_output=True, text=True).stdout.split("\n")
    # Fichiers suivis par git seulement : un fichier non suivi (autre chantier) n'entre pas dans la carte.
    return sorted({f for f in out if f and not f.startswith(("preuves/", "docs/", ".backups/"))})


def conserver(chemin, debut, fin):
    """Bloc écrit à la main dans une page générée, de la ligne `debut` jusqu'avant `fin`. Vide si absent.
    La génération le remet à sa place : relancer docs_pa.py n'efface plus les ajouts."""
    try:
        txt = chemin.read_text(encoding="utf-8")
    except OSError:
        return ""
    i = txt.find(debut)
    j = txt.find(fin, i + 1) if i >= 0 else -1
    return txt[i:j].rstrip() + "\n" if i >= 0 and j > i else ""


def fonction(chemin, nom):
    """(ligne début, ligne fin, texte) de la fonction `nom` dans chemin."""
    src = (R / chemin).read_text(encoding="utf-8")
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == nom:
            lignes = src.splitlines()[n.lineno - 1:n.end_lineno]
            return n.lineno, n.end_lineno, "\n".join(lignes)
    raise KeyError(f"{chemin}:{nom}")


CAP = "../../preuves/captures/"
PHASES = [
    ("0", "Corpus fictif et jeu d'or", "Fabriquer un corpus SharePoint inventé (PDF, PDF scanné, Word, image JPG ; anglais et français) et un jeu d'or de 46 questions.",
     ["`.venv/bin/python outils/gen_corpus.py` : PASS 9 fichiers.", "`./rejouer.sh 0`."],
     [("outils/gen_corpus.py", "main", "Chaque format est produit à part : Word direct, PDF par LibreOffice, scan par image bruitée. Le scan force l'OCR.")],
     ["structure-fichiers"]),
    ("1", "Module plan et tests", "Ajouter au RAG de référence le plan numéroté, la version par date et la clarification, avec des tests.",
     ["`.venv/bin/python -m unittest discover -s tests` : OK.", "`./rejouer.sh 1`."],
     [("rag/plan.py", "filtrer_version", "Un document n'est gardé que s'il est en vigueur au jour demandé. C'est ce qui fait passer de Odoo à NKS sans bascule manuelle."),
      ("rag/plan.py", "clarification", "Si la ligne la plus proche de la question dit « Varies by province » et que la province n'est pas donnée, l'assistant pose une question au lieu de deviner."),
      ("rag/plan.py", "construire", "Le modèle reçoit des passages numérotés et doit finir chaque étape par [n]. Le code relie [n] au fichier et à la page.")],
     ["cmd-tests"]),
    ("2", "Brancher le dossier SharePoint", "Brancher un dossier avec `rag.sh connect`, l'indexer, et vérifier que toutes les pages sont lues.",
     ["`./rag.sh connect corpus-fictif/SharePoint`", "`./rag.sh update` deux fois : traites = 0 au second.", "`./rejouer.sh 2`."],
     [("rag/cli.py", "cmd_connect", "Brancher un dossier = l'écrire dans dossiers.yaml. Pour les vrais documents, seul ce chemin change.")],
     ["cmd-connect", "cmd-update"]),
    ("3", "Plans sourcés et mesure", "Mesurer sur le jeu d'or : fidélité, citations exactes, refus, clarification, version.",
     ["`.venv/bin/python outils/evaluer.py --jeu preuves/phase-0/jeu-or.csv --sortie preuves/phase-3`", "`./rejouer.sh 3`."],
     [("outils/evaluer.py", "citation_exacte", "Une citation n'est exacte que si le fichier ET la page sont les bons."),
      ("outils/evaluer.py", "juger", "Un juge local (Qwen4-35B) répond OUI ou NON : la réponse contient-elle l'information attendue sans rien inventer ?")],
     ["cmd-ask-plan-odoo", "cmd-ask-plan-nks", "cmd-ask-fr", "cmd-clarification", "cmd-refus", "cmd-metriques"]),
    ("3b", "Cockpit et page des modèles", "Poser une question dans une page web et voir ou changer les modèles.",
     ["`./rag.sh serve` puis http://127.0.0.1:8765", "`./rejouer.sh 3b`."],
     [("rag/cockpit.py", "basculer", "Changer de modèle = réécrire la ligne `modele:` d'un bloc de modeles.yaml, après sauvegarde, avec trace dans le journal."),
      ("rag/cockpit.py", "fragment_question", "L'onglet Question appelle le module plan et affiche le plan avec ses sources.")],
     ["cockpit-question", "cockpit-modeles", "cockpit-telephone-360", "cmd-modele-une-ligne"]),
    ("4", "Explicabilité", "Carte des fichiers, code déterminant par phase, captures, carnet Colab, README avec badge.",
     ["`python3 outils/captures.py` : PASS.", "`python3 outils/docs_pa.py --verif` : PASS.", "Carnet : notebooks/process-assistant.ipynb (badge dans le README)."],
     [("outils/docs_pa.py", "fonction", "Les extraits de cette documentation sont lus dans le code au moment de la génération : ils ne peuvent pas dériver.")],
     []),
    ("5", "Vidéo débutant", "Une vidéo courte qui montre chaque phase avec de vraies captures, vérifiée par Gemini via agy.",
     ["`docs/video/montage.py` produit `docs/video/sortie/process-assistant.mp4`.", "Verdict Gemini : `preuves/video/verif-gemini-*.md`."],
     [], []),
    ("6", "Migration rejouée", "Cloner le dépôt dans un dossier neuf, installer et rejouer comme sur une autre machine.",
     ["`git clone` dans un dossier neuf hors du dépôt", "`./install.sh` puis `./rejouer.sh tout`."],
     [("outils/rejouer.py", "p6", "Export de l'index et scan gitleaks : ce qui part sur l'autre machine ne contient aucun secret.")],
     ["cmd-rejouer"]),
]


def page_phase(p):
    n, titre, but, cmds, extraits, caps = p
    md = [f"# Phase {n} : {titre}", "", f"**But.** {but}", "", "## Commandes", ""] + [f"- {c}" for c in cmds]
    if extraits:
        md += ["", "## Code déterminant", ""]
        for chemin, nom, expl in extraits:
            a, b, t = fonction(chemin, nom)
            md += [f"### `{chemin}:{a}-{b}` ({nom})", "", expl, "", "```python", t, "```", ""]
    if caps:
        md += ["## Captures réelles", ""] + [f"- [{c}]({CAP}{c}.png)" for c in caps]
    garde = conserver(D / "phases" / f"phase-{n}.md", "## Fichiers ajoutés", "Mandat, rapport et verdict")
    if garde:
        md += ["", garde.rstrip()]
    md += ["", f"Mandat, rapport et verdict : `00-DIRECTION/phase-{n}-task.md`, `phase-{n}-report.md`, `phase-{n}-verdict.md`.", "",
           "[Retour à l'index](../index.md)"]
    return "\n".join(md)


def page_module(chemin):
    src = (R / chemin).read_text(encoding="utf-8")
    arbre = ast.parse(src)
    doc = ast.get_docstring(arbre) or ""
    md = [f"# Module `{chemin}`", "", role(chemin), "", doc, "", "## Fonctions", "", "| Fonction | Ligne | Rôle |", "|---|---|---|"]
    for n in arbre.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            d = (ast.get_docstring(n) or "").split("\n")[0].replace("|", "/")
            md.append(f"| `{n.name}` | {n.lineno} | {d or '-'} |")
    md += ["", "## Changer de modèle", "",
           "Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre."
           if "client" in src or "chat(" in src else "Sans objet : ce module n'appelle aucun modèle.", "", "[Retour à l'index](../index.md)"]
    return "\n".join(md)


def carte():
    fichiers = suivis()
    md = ["# Carte des fichiers", "", "Chaque fichier du dépôt (hors preuves/ et docs/), son rôle en une ligne. « DÉTERMINANT » marque les fichiers qui font le résultat.", "",
          "| Fichier | Rôle |", "|---|---|"] + [f"| `{f}` | {role(f)} |" for f in fichiers]
    return "\n".join(md + ["", "[Retour à l'index](index.md)"])


MODULES = sorted(str(p.relative_to(R)) for p in (R / "rag").glob("*.py")) + ["outils/gen_corpus.py", "outils/evaluer.py", "outils/rejouer.py"]


def main():
    transverses = conserver(D / "index.md", "## Outils transverses", "## Phases")
    for p in PHASES:
        ecrire(D / "phases" / f"phase-{p[0]}.md", f"Phase {p[0]} : {p[1]}", page_phase(p))
    for m in MODULES:
        ecrire(D / "modules" / (m.replace("/", "-").replace(".py", "") + ".md"), f"Module {m}", page_module(m))
    ecrire(D / "carte-des-fichiers.md", "Carte des fichiers", carte())
    met = R / "preuves/phase-3/metriques.json"
    m = json.loads(met.read_text()) if met.exists() else {}
    idx = ["# Process Assistant : documentation", "",
           "Assistant qui transforme un objectif en plan pas à pas, chaque étape citant le fichier et la page du document SharePoint (fictif).", "",
           "## Résultats mesurés (phase 3)", "", "| Mesure | Valeur | Seuil |", "|---|---|---|",
           f"| Fidélité | {m.get('fidelite')} | ≥ 0,90 |", f"| Citations exactes | {m.get('citations_exactes')} | ≥ 0,95 |",
           f"| Refus hors corpus | {m.get('refus')} | ≥ 0,90 |", f"| Clarification | {m.get('clarification')} | ≥ 0,80 |",
           f"| Plan numéroté | {m.get('plan_numerote')} | ≥ 0,95 |", f"| Mauvaise version Odoo/NKS | {m.get('mauvaise_version')} | 0 |", "",
           "## Pages", "", "- [Carte des fichiers](carte-des-fichiers.md)", "- [Démarrage automatique](demarrage-auto.md)",
           "- [Journal des changements](journal-des-changements.md)", ""] + ([transverses] if transverses else []) + ["## Phases", ""]
    idx += [f"- [Phase {p[0]} : {p[1]}](phases/phase-{p[0]}.md)" for p in PHASES]
    idx += ["", "## Modules", ""] + [f"- [{m_}](modules/{m_.replace('/', '-').replace('.py', '')}.md)" for m_ in MODULES]
    ecrire(D / "index.md", "Process Assistant : documentation", "\n".join(idx))
    journal = D / "journal-des-changements.md"
    if journal.exists():
        ecrire(journal, "Journal des changements", journal.read_text(encoding="utf-8"), ecrire_md=False)
    print(f"PASS docs : {len(PHASES)} phases, {len(MODULES)} modules, carte de {len(suivis())} fichiers")


def verif():
    ok = True
    carte_txt = (D / "carte-des-fichiers.md").read_text(encoding="utf-8")
    manquants = [f for f in suivis() if f"`{f}`" not in carte_txt]
    print("carte complète :", "PASS" if not manquants else f"FAIL {manquants[:5]}")
    ok &= not manquants
    for p in PHASES:
        txt = (D / "phases" / f"phase-{p[0]}.md").read_text(encoding="utf-8")
        for chemin, nom, _ in p[4]:
            a, b, t = fonction(chemin, nom)
            ref = "\n".join((R / chemin).read_text(encoding="utf-8").splitlines()[a - 1:b])
            bon = f"`{chemin}:{a}-{b}`" in txt and ref in txt
            ok &= bon
            if not bon:
                print("extrait FAIL", chemin, nom)
    casses = []
    for f in D.rglob("*.md"):
        for cible in re.findall(r"\]\(([^)#]+)\)", f.read_text(encoding="utf-8")):
            if not cible.startswith("http") and not (f.parent / cible).exists():
                casses.append(f"{f.relative_to(R)} -> {cible}")
    print("liens internes :", "PASS" if not casses else f"FAIL {casses[:5]}")
    ok &= not casses
    html = list(D.rglob("*.html"))
    themes = all(all(t in h.read_text(encoding="utf-8") for t in ("win98", "winxp", "macos", "linuxmint", "void", "#top")) for h in html)
    print("HTML 5 thèmes + retour en haut :", "PASS" if themes else "FAIL", len(html), "pages")
    ok &= themes
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(verif() if "--verif" in sys.argv else main())
