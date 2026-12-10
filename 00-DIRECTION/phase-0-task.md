# Mandat général et phase 0 : Process Assistant

Planificateur : Claude Opus 5.5 (worker Orca task_20d276341974). Exécutant : même session en rôle `executant` signé à part (consigne Orca : pas d'agent d'exécution supplémentaire). Vérificateur : un sous-agent distinct par phase, qui rejoue les contrôles sans lire mes conclusions.

Méthode de référence reproduite : `rag-reference/marron` (code `rag/`, `outils/`, `tests/` copié tel quel puis étendu).

## Phases et critères binaires
| Phase | Livrable | Critère PASS (commande) |
|---|---|---|
| 0 | corpus fictif `corpus-fictif/SharePoint` (PDF, PDF scanné, Word, JPG, EN et FR) + jeu d'or ≥ 40 questions | `outils/gen_corpus.py` imprime PASS ; `wc -l preuves/phase-0/jeu-or.csv` ≥ 41 ; grep « Kenny » dans le corpus = 0 |
| 1 | module `rag/plan.py` : plan numéroté, citation fichier + page, refus, clarification, version Odoo/NKS par date | `.venv/bin/python -m unittest discover -s tests` code 0 |
| 2 | `./rag.sh connect corpus-fictif/SharePoint` + `update` ; second update traites = 0 ; 100 % des fichiers indexés | `./rejouer.sh 2` PASS |
| 3 | évaluation sur jeu d'or | fidélité ≥ 0,90 ; citations exactes ≥ 0,95 ; refus ≥ 0,90 ; clarification ≥ 0,80 ; version 0 erreur |
| 3b | cockpit avec page Modèles ; changement de modèle en une ligne de `modeles.yaml` | `tests.test_cockpit` code 0 |
| 4 | explicabilité : carte des fichiers, code déterminant par phase, captures réelles, docs MD + HTML 5 thèmes, README badge Colab, carnet Colab GPU exécuté | fichiers présents ; carnet exécuté dans Colab avec sortie sauvegardée |
| 5 | vidéo débutant vérifiée par Gemini via agy, CONFORME en 3 tours max | verdict agy CONFORME |
| 6 | migration : clone propre hors dépôt, `install.sh`, `rejouer.sh` | sortie PASS dans `preuves/phase-6/` |

## Interdits
Aucune donnée réelle d'entreprise dans le corpus, aucun secret, aucun passage du dépôt en public, aucun onglet Chrome fermé, commits au seul nom de Bernard Feugang Noussi.

## Limites
3 tentatives par lot, puis STOP et rapport.
