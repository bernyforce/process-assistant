# Phase 5 : Vidéo débutant

**But.** Une vidéo courte qui montre chaque phase avec de vraies captures, vérifiée par Gemini via agy.

## Commandes

- `docs/video/montage.py` produit `docs/video/sortie/process-assistant.mp4`.
- Verdict Gemini : `preuves/video/verif-gemini-*.md`.

## Fichiers ajoutés

- `outils/planches.py` : planches d'images pour vérifier la vidéo.
- `notebooks/phase-5.ipynb` : carnet qui rejoue la phase 5.

## Chaîne d'appel

`docs/video/montage.py` produit la vidéo ; `outils/planches.py` en tire des planches par chapitre pour la vérification.

## Preuve

`preuves/phase-5/`, `preuves/video/verif-gemini-*.md`.

## Changements

- 2026-12-13 : commit `f34bbd6`, Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- 2026-12-10 : commit `59e9236`, Phases 4 à 6 : vidéo vérifiée, migration rejouée, Colab réel, rapports
- 2026-12-13 : fiche complétée (fichiers, chaîne d'appel, preuve, changements), mandat `documentation-phases-task.md`.

Mandat, rapport et verdict : `00-DIRECTION/phase-5-task.md`, `phase-5-report.md`, `phase-5-verdict.md`.

[Retour à l'index](../index.md)
