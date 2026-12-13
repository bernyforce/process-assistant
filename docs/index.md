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
