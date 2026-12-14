# Journal des changements

Une entrée par jour, reconstituée depuis `git log`. Chaque ligne cite son commit.

## 2026-12-13

- (ce commit) : Visite : section Vidéos des phases et démos de phase dans les cartes 03, 06, P4, P6 et complète, lien ancienne version

- `1439227` : Visite guidée /visite : cartes, vidéos en lecture seule, liste blanche des tests, carte des fichiers complétée
- `0804c3e` : Thèmes : liste déroulante unique à la place des 5 boutons
- `f34bbd6` : Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- `d96cc6a` : Preuves d'exécution des notebooks et rapport
- `a581876` : Rapport notebooks : checklist et journal de décisions
- `67301d7` : Carte des fichiers à jour ; verifier_notebooks lit les sorties seules et exige BILAN : PASS
- `7b4796f` : Rejeu des 9 notebooks après correction de la carte : BILAN PASS
- `82b03a5` : Visite : notebooks en bloc repliable, tableau Phase/Local/Colab ordonné
- `61a71e7` : Visite : Essayer ouvre Terminal avec la commande de la vidéo, posée à l'invite sans exécution
- `6c45d6b` : Cockpit : sources cliquables (GET /source restreint aux dossiers connectés, POST /source/ouvrir pour les Word)
- `a240d1d` : Visite : terminal intégré ttyd (127.0.0.1:7681) sous chaque carte, commande relue dans COMMANDES ; Terminal.app en lien discret
- `661190e` : Démarrage automatique : LaunchAgent com.bernard.process-assistant (RunAtLoad, KeepAlive) et doc MD/HTML
- `10c3027` : Visite : vidéos des cartes P4 (brique 08), P6 (brique 09) et complète
- `21dc09d` : Terminal intégré : ttyd sous un chemin secret (-b /jeton en mémoire), cartes.json refusé aux Host étrangers ; bloque le shell par rebinding DNS que -O laissait passer
- `85d7a5f` : Cockpit : fiches des modèles (rôle, flux, service, emplacement sur disque), pages /plan et /apprendre, contrôle des liens
- Mandat `documentation-phases-task.md` : fiches de phase complétées, outils transverses, journal, `outils/verifier_docs.py`, questions des cartes 02, 03 et 05.

## 2026-12-12

- Aucun commit ce jour-là (`git log --since` vide).

## 2026-12-11

- Aucun commit ce jour-là (`git log --since` vide).

## 2026-12-10

- `49c2c9c` : Documents d'initialisation : cadre, cahier des charges, jalons, conformité
- `ce56501` : Preuves : tdb, Sheet, BookStack
- `f9454c6` : Process Assistant : code RAG, module plan, corpus fictif, jeu d'or, outils, carnet Colab
- `48895bb` : Phase 4 : captures, docs, README avec badge, correction du doublon pillow dans requirements.lock
- `59e9236` : Phases 4 à 6 : vidéo vérifiée, migration rejouée, Colab réel, rapports

[Retour à l'index](index.md)
