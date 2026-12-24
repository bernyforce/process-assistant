# Process Assistant : documentation

Assistant qui transforme un objectif en plan pas à pas, chaque étape citant le fichier et la page du document SharePoint (fictif).

## Résultats mesurés (phase 3)

| Mesure | Valeur | Seuil |
|---|---|---|
| Fidélité | 1.0 | ≥ 0,90 |
| Citations exactes | 1.0 | ≥ 0,95 |
| Refus hors corpus | 1.0 | ≥ 0,90 |
| Clarification | 1.0 | ≥ 0,80 |
| Plan numéroté | 1.0 | ≥ 0,95 |
| Mauvaise version Odoo/NKS | 0 | 0 |

## Pages

- [Carte des fichiers](carte-des-fichiers.md)
- [Démarrage automatique](demarrage-auto.md)
- [Journal des changements](journal-des-changements.md)

## Outils transverses

Ces ajouts du 2026-12-13 ne relèvent d'aucune phase. Chacun cite son commit.

- Visite guidée `/visite` : `rag/visite.py` sert les cartes, les vidéos en lecture seule et la liste blanche des tests (commits `1439227`, `61a71e7`, `82b03a5`, `10c3027`). Les questions des cartes 02 et 03 reprennent les commandes de leur vidéo (mandat `documentation-phases-task.md`). Section « Vidéos des phases » et démos de phase dans les cartes 03, 06, P4, P6 et complète (mandat `visite-videos-phases-task.md`).
- Terminal intégré ttyd : `rag/terminal.py` lance ttyd sur 127.0.0.1:7681 sous un chemin secret, `outils/ttyd-shell.sh` pose la commande de la carte à l'invite sans l'exécuter, `outils/test-ttyd-origine.py` prouve qu'une origine étrangère est refusée (commits `a240d1d`, `21dc09d`).
- Démarrage automatique : LaunchAgent `outils/launchd/com.bernard.process-assistant.plist` (RunAtLoad, KeepAlive), expliqué dans [Démarrage automatique](demarrage-auto.md) (commit `661190e`).
- Notebooks : un carnet par phase, de `notebooks/phase-0.ipynb` à `notebooks/phase-6.ipynb`, et le carnet complet `notebooks/process-assistant.ipynb`, générés par `notebooks/fabriquer_carnet.py` (commits `f34bbd6`, `d96cc6a`, `7b4796f`). Voir la [phase 4](phases/phase-4.md).
- Sources cliquables : `rag/source.py` ouvre le fichier source cité par une étape (commit `6c45d6b`). Voir la [phase 3b](phases/phase-3b.md).
- Sélecteur de thème : une liste déroulante unique à la place des 5 boutons, dans `outils/docs_base.py` et `rag/static/js/theme.js` (commit `0804c3e`).
- Forgejo : forge git privée hébergée sur le VPS, joignable seulement par le réseau Tailscale, avec une sauvegarde quotidienne. Aucun identifiant n'est écrit dans ce dépôt.
- Évaluation des citations : `./eval-citations.sh` lance `outils/eval_citations.py` sur les questions texte et version du jeu d'or, compare au seuil de `outils/seuils-eval-citations.json` et écrit `preuves/eval-citations-<date>.json` (code 0 = PASS).
- Livraison sur mx : `outils/livraison-mx/livrer.sh`, lancé par un timer systemd utilisateur posé par `outils/livraison-mx/installer.sh`, bascule `~/deploy-pa/courant` seulement après CI Forgejo verte et évaluation PASS. Voir `outils/livraison-mx/README.md`.
- Contrôle de fraîcheur : `python3 outils/verifier_docs.py` échoue si une fiche est plus ancienne que le code qu'elle cite.
- Données et Loi 25 : `DONNEES.md` (MD et HTML) décrit le corpus fictif, les règles de confidentialité et l'interdiction de données réelles dans le dépôt public, Drive/Colab ou le stockage DVC tant que la décision n'est pas prise.
- Pont n8n : `rag/n8n_bridge.py` envoie un événement sortant vers `PA_N8N_WEBHOOK` (variable vide par défaut : aucun appel) ; workflow `integrations/n8n/pa-bridge-workflow.json` ; routes `GET /api/v1/health` et `POST /api/v1/ask` dans `rag/cockpit.py` ; tests `tests/test_n8n_bridge.py`.
- DVC : `data.dvc`, `.dvc/config` et `.dvcignore` suivent `data/` (corpus fictif seulement : 9 documents, 2 fichiers) vers le remote SSH interne `forgejo-vps` ; restauration testée dans `00-DIRECTION/phase2-preuves/action-3-dvc.md`.
- Colab Drive : le carnet `notebooks/colab-rag-drive.ipynb` (8 cellules, 7 170 octets après correction de l'intro) est déposé privé dans Google Drive et s'ouvre par https://colab.research.google.com/drive/1hcrzzOfrBNFjBuDFLHdXYwuAME-L5u_o avec le compte propriétaire seulement ; son intro précise qu'il clone le code public de GitHub `main`, sans les ajouts de la branche `amelioration-airbag-phase2`.

## Phases

- [Phase 0 : Corpus fictif et jeu d'or](phases/phase-0.md)
- [Phase 1 : Module plan et tests](phases/phase-1.md)
- [Phase 2 : Brancher le dossier SharePoint](phases/phase-2.md)
- [Phase 3 : Plans sourcés et mesure](phases/phase-3.md)
- [Phase 3b : Cockpit et page des modèles](phases/phase-3b.md)
- [Phase 4 : Explicabilité](phases/phase-4.md)
- [Phase 5 : Vidéo débutant](phases/phase-5.md)
- [Phase 6 : Migration rejouée](phases/phase-6.md)

## Modules

- [rag/__init__.py](modules/rag-__init__.md)
- [rag/apercu.py](modules/rag-apercu.md)
- [rag/cli.py](modules/rag-cli.md)
- [rag/client.py](modules/rag-client.md)
- [rag/cockpit.py](modules/rag-cockpit.md)
- [rag/config.py](modules/rag-config.md)
- [rag/contrats.py](modules/rag-contrats.md)
- [rag/decoupage.py](modules/rag-decoupage.md)
- [rag/extraction.py](modules/rag-extraction.md)
- [rag/index.py](modules/rag-index.md)
- [rag/ingestion.py](modules/rag-ingestion.md)
- [rag/interface.py](modules/rag-interface.md)
- [rag/n8n_bridge.py](modules/rag-n8n_bridge.md)
- [rag/plan.py](modules/rag-plan.md)
- [rag/recherche.py](modules/rag-recherche.md)
- [rag/reclassement.py](modules/rag-reclassement.md)
- [rag/reponse.py](modules/rag-reponse.md)
- [rag/source.py](modules/rag-source.md)
- [rag/terminal.py](modules/rag-terminal.md)
- [rag/vision.py](modules/rag-vision.md)
- [rag/visite.py](modules/rag-visite.md)
- [outils/gen_corpus.py](modules/outils-gen_corpus.md)
- [outils/evaluer.py](modules/outils-evaluer.md)
- [outils/rejouer.py](modules/outils-rejouer.md)
