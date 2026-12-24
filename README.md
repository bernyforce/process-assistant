# Process Assistant

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/bernyforce/process-assistant/blob/main/notebooks/process-assistant.ipynb)

Autre carnet, dans Google Drive (privé) : https://colab.research.google.com/drive/1hcrzzOfrBNFjBuDFLHdXYwuAME-L5u_o — il ne s'ouvre qu'avec le compte propriétaire.

Le Process Assistant transforme un objectif, par exemple « comment fermer la caisse ? », en plan numéroté.
Chaque étape cite le fichier et la page du document SharePoint d'où elle vient.
Il refuse les questions hors des documents, pose une question quand la réponse dépend de la province, et choisit la version Odoo ou NKS selon la date.
Les documents du dossier `corpus-fictif/SharePoint` sont inventés (entreprise fictive Maplewood Auto Recycling) : aucune donnée réelle.

## Installation sur une machine cible
1. Installer les outils système : `tesseract` (avec le français), `poppler`, `python3`, et `soffice` si vous voulez refabriquer les documents Word.
2. Démarrer Ollama avec `bge-m3` (port 11434) et un serveur de modèle compatible OpenAI sur le port 8000 (voir `rag/README.md`).
3. `git clone https://github.com/bernyforce/process-assistant.git && cd process-assistant`
4. `./install.sh` : la dernière ligne doit dire `PASS`.
5. `./rejouer.sh tout` : branche le corpus fictif, rejoue chaque phase, code 0 si tout est PASS.

## Utiliser
- `./rag.sh ask "How do I close the cash register?" --date 2027-04-15` : plan sourcé, version NKS.
- `./rag.sh serve` puis http://127.0.0.1:8765 : cockpit (onglets Question et Modèles, 5 thèmes).
- Changer de modèle : une seule ligne `modele:` du bloc `reponse` dans `modeles.yaml`.

## Passer aux vrais documents
1. `./rag.sh disconnect corpus-fictif/SharePoint`
2. `./rag.sh connect "<dossier des vrais documents>"` puis `./rag.sh update`.

## Documentation
- [Rejouer pas à pas](REJOUER.md) et [index de la documentation](docs/index.md) (phases, modules, carte des fichiers).
- [Données et confidentialité (Loi 25)](DONNEES.md).
- Mesures officielles : `00-DIRECTION/phase-3-verdict.md`. Plan : `00-DIRECTION/phase-0-task.md`.
- Documents d'initialisation : [cadre](document-cadre.md), [cahier des charges](cahier-des-charges.md), [jalons](plan-jalons.md), [conformité](checklist-conformite.md).
