# Rejouer le projet, phase par phase

Tout se lance depuis la racine du dépôt. Commande rapide : `./rejouer.sh tout` (écrit `preuves/rejeu-<date>.json`, code 0 si tout est PASS).
Sur un clone neuf, `rejouer.sh` branche tout seul le corpus fictif `corpus-fictif/SharePoint`.

## Avant de commencer
1. `./install.sh`. Sortie attendue : `PASS` en dernière ligne.
2. `curl -s 127.0.0.1:8000/v1/models` doit lister le modèle du bloc `reponse` de `modeles.yaml`.
3. `curl -s 127.0.0.1:11434/api/tags` doit lister `bge-m3`.

## Phase 0 : corpus fictif et jeu d'or
1. `.venv/bin/python outils/gen_corpus.py`. Sortie attendue : `PASS 9 fichiers`.
2. `./rejouer.sh 0`. Critère : 9 fichiers (PDF, Word, JPG), jeu d'or ≥ 40 questions en 4 catégories, aucune donnée réelle.

## Phase 1 : module plan et tests
1. `.venv/bin/python -m unittest discover -s tests`. Sortie attendue : `OK`.
2. `./rejouer.sh 1`.

## Phase 2 : brancher le dossier
1. `./rag.sh connect corpus-fictif/SharePoint` puis `./rag.sh update`.
2. `./rag.sh update` une seconde fois : `"traites": 0`.
3. `./rejouer.sh 2`. Critère : 9 fichiers indexés, 0 illisible, 14 passages (toutes les pages).

## Phase 3 : plans sourcés et mesure
1. `.venv/bin/python outils/evaluer.py --jeu preuves/phase-0/jeu-or.csv --sortie preuves/phase-3` (environ 20 minutes en CPU).
2. `./rejouer.sh 3`. Critères : fidélité ≥ 0,90, citations exactes ≥ 0,95, refus ≥ 0,90, clarification ≥ 0,80, plan numéroté ≥ 0,95, 0 mauvaise version.
3. Exemple de version par date : `./rag.sh ask "How do I close the cash register?" --date 2027-04-15` cite le document NKS.

## Phase 3b : cockpit
1. `./rag.sh serve` puis http://127.0.0.1:8765 : onglets Question et Modèles, 5 thèmes.
2. `./rejouer.sh 3b`.

## Phase 4 : explicabilité
1. `python3 outils/captures.py`. Sortie attendue : `PASS`.
2. `python3 outils/docs_pa.py` puis `python3 outils/docs_pa.py --verif`. Sortie attendue : `VERDICT PASS`.
3. Carnet Colab : badge du README.

## Phase 5 : vidéo
1. `docs/video/fabriquer.sh tout`. Sortie attendue : `PASS` et `preuves/phase-5/controles.json`.

## Phase 6 : migration
1. `git clone <dépôt> <dossier neuf>`, `cd <dossier neuf>`, `./install.sh`, `./rejouer.sh tout`.

## Passer aux vrais documents
1. `./rag.sh disconnect corpus-fictif/SharePoint`
2. `./rag.sh connect "<dossier des vrais documents>"` puis `./rag.sh update`.
3. Écrire un jeu d'or sur les vrais documents, puis `outils/evaluer.py`.
