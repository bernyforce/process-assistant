# Rapport : notebooks par phase

Rôle : exécutant. Le PASS final revient au vérificateur.

## Notebooks (générés par notebooks/fabriquer_carnet.py)
| Notebook | Code nbconvert | Durée |
|---|---|---|
| phase-0 | 0 | 4s |
| phase-1 | 0 | 1s |
| phase-2 | 0 | 2s |
| phase-3 | 0 | 4s |
| phase-3b | 0 | 1s |
| phase-4 | 0 | 1s |
| phase-5 | 0 | 1s |
| phase-6 | 0 | 2s |
| process-assistant | 0 | 11s |

Les durées sont mesurées en local, avec les modèles déjà chargés (gemma-4-26B sur le port 8000, bge-m3 sur Ollama).
Structure de chaque phase : but en 3 phrases, schéma, vrai code via inspect.getsource, exécution sur le corpus fictif, contrôle PASS/FAIL, pistes.
Les index des phases 2, 3 et 6 sont écrits dans des dossiers jetables (RAG_DATA, RAG_DOSSIERS) ; data/, modeles.yaml et le corpus ne sont pas touchés.
Phase 5 : le montage complet demande la voix clonée locale ; le notebook rejoue la lecture du script et mesure la vidéo livrée.

## Contrôles
- outils/verifier_notebooks.py : 9 notebooks PASS, 0 FAIL, 0 traceback (code 0).
- python -m unittest discover -s tests : Ran 40 tests, OK (dont le nouveau test_notebooks).
- curl /visite : 200 ; 9 cartes, 9 avec lien Notebook ; /visite/notebook/process-assistant.ipynb : 200.
- docs_pa.py --verif : VERDICT PASS.
- gitleaks (historique et --no-git) : no leaks found.

## Non vérifié
- Exécution sur Colab : non lancée (la cellule de préparation est écrite pour Colab mais pas testée là-bas).
- Le badge Colab vise main : il ne marchera qu'après fusion sur main (aucun push fait).

## Commits
- f34bbd6 : code, notebooks, docs, visite.
