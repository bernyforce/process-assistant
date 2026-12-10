#!/usr/bin/env python3
"""Écrit notebooks/process-assistant.ipynb (carnet Colab, GPU T4 par défaut). Usage : python3 notebooks/fabriquer_carnet.py
Mode local de test (nbconvert sur CPU) : PA_NB_SOURCE=<dépôt local> PA_NB_TRAVAIL=<dossier> PA_NB_PORT=<port libre>."""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = "https://github.com/bernyforce/process-assistant"
BADGE = "https://colab.research.google.com/github/bernyforce/process-assistant/blob/main/notebooks/process-assistant.ipynb"
cellules = []


def md(t):
    cellules.append({"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(keepends=True)})


def code(t):
    cellules.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.strip("\n").splitlines(keepends=True)})


def phase(n, titre, but, emplacement, explication, commande):
    md(f"## Phase {n} : {titre}\n\n**But.** {but}\n\n**Code déterminant.** `{emplacement}` "
       f"([page de la phase]({DEPOT}/blob/main/docs/phases/phase-{n}.md))\n\n**Explication.** {explication}\n\n"
       "La cellule suivante rejoue le contrôle de la phase.")
    code(commande.replace("%%bash\n", "%%bash\nset -e -o pipefail\n", 1))


md(f"""# Process Assistant : rejouer le projet, phase par phase

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({BADGE})

Le Process Assistant transforme un objectif (« comment fermer la caisse ? ») en plan numéroté.
Chaque étape cite le fichier et la page du document SharePoint d'où elle vient.

- Le carnet s'ouvre avec un GPU T4.
- Les documents sont **inventés** (entreprise fictive Maplewood Auto Recycling) : aucune donnée réelle.
- Le Colab gratuit ne charge pas gemma-4-26B : le carnet change le modèle de réponse en une ligne de `modeles.yaml`.""")

md("""## Installation comme sur une machine cible

Le dépôt est privé. Pour le cloner, ajoutez dans Colab (icône clé, Secrets) un secret `GITHUB_TOKEN` : jeton GitHub en lecture seule limité à ce dépôt.
Le jeton n'est jamais affiché ni écrit sur disque : il passe seulement dans l'environnement du processus git.

Ensuite : outils système (tesseract, poppler), Ollama, modèles (`bge-m3` et un petit modèle de réponse), puis `install.sh`.""")
code("""import os, subprocess
SOURCE = os.environ.get("PA_NB_SOURCE", "")          # vide sur Colab : clonage GitHub
TRAVAIL = os.environ.get("PA_NB_TRAVAIL", "/content")
PORT = os.environ.get("PA_NB_PORT", "8000")          # port du rôle réponse
PETIT = os.environ.get("PA_NB_MODELE", "qwen2.5:7b")  # tient dans le T4 de 15 Go
DEPOT = os.path.join(TRAVAIL, "process-assistant")
os.environ.update(PA_NB_SOURCE=SOURCE, PA_NB_TRAVAIL=TRAVAIL, PA_NB_PORT=PORT, PETIT=PETIT, DEPOT=DEPOT)
if not SOURCE and not os.path.isdir(DEPOT):
    env = dict(os.environ)
    try:
        from google.colab import userdata
        env["GH_LECTURE"] = userdata.get("GITHUB_TOKEN")
        aide = os.path.join(TRAVAIL, ".askpass.sh")
        with open(aide, "w") as f:
            f.write('#!/bin/sh\\ncase "$1" in Username*) echo x-access-token;; *) echo "$GH_LECTURE";; esac\\n')
        os.chmod(aide, 0o700)
        env["GIT_ASKPASS"] = aide
    except Exception as e:
        print("pas de secret GITHUB_TOKEN :", type(e).__name__)
    r = subprocess.run(["git", "clone", "-q", "https://github.com/bernyforce/process-assistant.git", DEPOT],
                       env=env, capture_output=True, text=True)
    print("clonage :", "OK" if r.returncode == 0 else "ÉCHEC (dépôt privé : ajoutez le secret GITHUB_TOKEN)")
print("dépôt :", DEPOT, "| port réponse :", PORT, "| modèle :", PETIT)""")
code("""%%bash
set -e -o pipefail
mkdir -p "$PA_NB_TRAVAIL" && cd "$PA_NB_TRAVAIL"
if [ -n "$PA_NB_SOURCE" ]; then
  rsync -a --delete --exclude .venv --exclude data --exclude .backups --exclude dossiers.yaml "$PA_NB_SOURCE/" process-assistant/
else
  test -d process-assistant
  apt-get -qq update >/dev/null && apt-get -qq install -y tesseract-ocr tesseract-ocr-fra poppler-utils zstd python3-venv "python$(python3 -c 'import sys;print(\"%d.%d\"%sys.version_info[:2])')-venv" >/dev/null
  command -v ollama >/dev/null || (curl -fsSL https://ollama.com/install.sh | sh >/dev/null)
fi
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || echo "pas de GPU (mode local CPU)"
curl -s -o /dev/null http://127.0.0.1:11434/api/tags || (nohup ollama serve >"$PA_NB_TRAVAIL/ollama.log" 2>&1 &)
curl -s -o /dev/null http://127.0.0.1:$PA_NB_PORT/api/tags || (OLLAMA_HOST=127.0.0.1:$PA_NB_PORT nohup ollama serve >"$PA_NB_TRAVAIL/ollama-$PA_NB_PORT.log" 2>&1 &)
sleep 5
ollama pull bge-m3 >/dev/null 2>&1 && ollama pull "$PETIT" >/dev/null 2>&1 && echo "modèles téléchargés : bge-m3, $PETIT"
cd process-assistant && ( [ -x .venv/bin/pip ] || python3 -m venv --clear .venv ) && ./install.sh 2>&1 | grep -v -e notice -e 'pip install'""")

md("""## Changer de modèle en une ligne de `modeles.yaml`

`modeles.yaml` a un bloc par rôle. Changer de modèle, c'est changer la ligne `modele:` du bloc `reponse`.
La fonction `basculer` du cockpit (`rag/cockpit.py:175`) sauvegarde le fichier, change la ligne et note la bascule dans le journal.""")
code("""%%bash
cd "$DEPOT"
echo "AVANT :"; grep -n -A3 '^reponse:' modeles.yaml
PYTHONPATH=. .venv/bin/python -c "from rag import cockpit; print(cockpit.basculer('reponse', '$PETIT', qui='carnet'))"
[ "$PA_NB_PORT" = "8000" ] || sed -i.bak "s#127.0.0.1:8000/v1#127.0.0.1:$PA_NB_PORT/v1#" modeles.yaml
echo "APRÈS :"; grep -n -A3 '^reponse:' modeles.yaml""")

phase("0", "Corpus fictif et jeu d'or", "Fabriquer les documents SharePoint inventés (PDF, PDF scanné, Word, image, anglais et français) et le jeu de 46 questions.",
      "outils/gen_corpus.py:18-95",
      "Chaque document porte un en-tête « System / Effective » : c'est lui qui permet de choisir la version Odoo ou NKS selon la date.",
      """%%bash
cd "$DEPOT" && find corpus-fictif -type f | sort
echo "questions du jeu d'or : $(($(wc -l < preuves/phase-0/jeu-or.csv) - 1))"
cut -d, -f2 preuves/phase-0/jeu-or.csv | tail -n +2 | sort | uniq -c""")
phase("1", "Module plan et tests", "Plan numéroté, citation fichier et page, refus, clarification, version par date.",
      "rag/plan.py:52-61 et rag/plan.py:70-90",
      "`filtrer_version` retire les documents pas en vigueur au jour demandé. `clarification` pose une question si l'étape la plus proche dépend de la province.",
      """%%bash
cd "$DEPOT" && .venv/bin/python -m unittest discover -s tests 2>&1 | tail -n 4""")
phase("2", "Brancher le dossier SharePoint", "Un dossier se branche avec `rag.sh connect` et s'indexe ; le second update ne traite rien.",
      "rag/cli.py:21-34",
      "Pour passer aux vrais documents, on remplace seulement le dossier branché.",
      """%%bash
cd "$DEPOT"
./rag.sh connect corpus-fictif/SharePoint
./rag.sh update
echo "second update (doit traiter 0 fichier) :"; ./rag.sh update""")
phase("3", "Plans sourcés", "Voir un plan, une version NKS, une clarification et un refus.",
      "rag/plan.py:100-130",
      "Le modèle reçoit les passages numérotés et doit finir chaque étape par [n] ; le code relie [n] au fichier et à la page.",
      """%%bash
cd "$DEPOT"
./rag.sh ask "How do I close the cash register?" --date 2026-12-10
echo; ./rag.sh ask "How do I close the cash register?" --date 2027-04-15
echo; ./rag.sh ask "Which tax forms does a new hire fill?"
echo; ./rag.sh ask "What is the vacation policy for managers?\"""")
phase("3b", "Cockpit", "Voir la page Question et la page Modèles dans le navigateur local.",
      "rag/cockpit.py:231-241",
      "Le cockpit est une page HTMX : onglet Question (plan) et onglet Modèles (état, mémoire, bascule).",
      """%%bash
cd "$DEPOT"
(nohup ./rag.sh serve --port 8765 >/tmp/cockpit.log 2>&1 &) ; sleep 3
curl -s -o /dev/null -w "page du cockpit : HTTP %{http_code}\\n" http://127.0.0.1:8765/
curl -s http://127.0.0.1:8765/etat.json | .venv/bin/python -c "import json,sys; [print(e['role'], e['modele'], 'répond' if e['repond'] else 'ne répond pas') for e in json.load(sys.stdin)]"
pkill -f "rag.cli serve --port 8765" || true""")
phase("4", "Mesure sur le jeu d'or", "Mesurer fidélité, citations exactes, refus, clarification et version.",
      "outils/evaluer.py:54-80",
      "Une citation est exacte seulement si le fichier ET la page sont les bons. Ici le juge est le petit modèle, donc les chiffres peuvent différer de la machine de référence.",
      """%%bash
cd "$DEPOT"
JUGE_URL=http://127.0.0.1:$PA_NB_PORT/v1/chat/completions JUGE_MODELE=$PETIT \\
  .venv/bin/python outils/evaluer.py --jeu preuves/phase-0/jeu-or.csv --sortie /tmp/eval-colab""")
phase("6", "Rejeu", "Rejouer les contrôles légers comme sur une machine neuve.",
      "rejouer.sh:1-20",
      "Le rejeu compare ce qu'il mesure au verdict de chaque phase.",
      """%%bash
cd "$DEPOT" && ./rejouer.sh 1 2>&1 | tail -n 5""")

md("""## Fin

Pour brancher les vrais documents : `./rag.sh disconnect corpus-fictif/SharePoint`, puis `./rag.sh connect <dossier>` et `./rag.sh update`.
Pour revenir au modèle d'origine : remettre `modele: gemma-4-26B-A4B-heretic-Q4_K_M` dans le bloc `reponse` de `modeles.yaml`.""")

nb = {"nbformat": 4, "nbformat_minor": 5, "cells": cellules,
      "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []},
                   "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}}
for i, c in enumerate(cellules):
    c["id"] = f"c{i:02d}"
(ICI / "process-assistant.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"{len(cellules)} cellules écrites")
