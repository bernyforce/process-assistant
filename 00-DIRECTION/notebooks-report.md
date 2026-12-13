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

## Checklist
- [x] 8 notebooks de phase (0, 1, 2, 3, 3b, 4, 5, 6) avec but, schéma, getsource, exécution, contrôle, pistes.
- [x] Notebook complet réaligné, Run all en code 0.
- [x] Cellule Colab ou local et badge Colab dans chaque notebook.
- [x] Génération par fabriquer_carnet.py, aucun JSON édité à la main.
- [x] Docstrings ajoutées, 40 tests OK.
- [x] /visite : 200, 9 cartes avec Notebook, carte Notebook complet.
- [x] Sorties dans preuves/notebooks/ipynb, journaux dans preuves/notebooks/log.
- [x] gitleaks propre, commits locaux sans trailer, aucun push.
- [ ] Exécution sur Colab (non testée).

## Journal de décisions
| Option | Verdict | Raison |
|---|---|---|
| Un générateur unique (fabriquer_carnet.py étendu) | 🟢 Retenue | Une seule source pour les 9 notebooks, structure identique garantie. |
| Un générateur par notebook | 🔴 Rejetée | Duplication, risque d'écart entre phase et complet. |
| Appeler rag.sh en %%bash | 🔴 Rejetée | Dépend du .venv, absent sur Colab. |
| Appeler cli.main dans le noyau, index jetable via RAG_DATA | 🟢 Retenue | Marche partout, ne touche ni data/ ni modeles.yaml. |
| Rejouer le montage vidéo en phase 5 | 🔴 Rejetée | Demande la voix clonée locale ; je relis script.md et je mesure la vidéo livrée. |
| Ajouter une 10e carte dans cartes.json | 🔴 Rejetée | Casse test_cartes_ordre ; carte Notebook complet placée en HTML. |

Auto-critique : le contrôle de la phase 3 dépend d'un modèle local, donc sa sortie peut varier ; la partie Colab est écrite mais non prouvée. Pas de recherche web lancée : la tâche interdit les sous-agents et aucun point technique ne restait ouvert.

## Correction : carte des fichiers (tâche task_0059ef808749)
Cause : j'avais exécuté les notebooks avant de committer ce rapport ; le nouveau fichier n'était pas dans la carte, donc docs_pa --verif échouait ensuite.
Correction : docs régénérées (carte de 113 fichiers), verifier_notebooks.py lit seulement les sorties des cellules et exige « BILAN : PASS » pour le complet (commit 67301d7).
Rejeu : 9 notebooks en code 0 (de 1 à 10 s), verifier_notebooks.py code 0, FAIL=0 dans toutes les sorties.

Sortie du BILAN (preuves/notebooks/ipynb/process-assistant.ipynb) :
```text
phase  0 : PASS
phase  1 : PASS
phase  2 : PASS
phase  3 : PASS
phase 3b : PASS
phase  4 : PASS
phase  5 : PASS
phase  6 : PASS
BILAN : PASS
```
