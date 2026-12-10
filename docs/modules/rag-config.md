# Module `rag/config.py`

Lecture des fichiers YAML et des variables RAG_*.

Lecture de config.yaml, modeles.yaml, dossiers.yaml. Les variables d'environnement sont relues à chaque appel.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `racine` | 14 | - |
| `data` | 18 | - |
| `fichier_config` | 22 | - |
| `fichier_modeles` | 26 | - |
| `fichier_dossiers` | 30 | - |
| `reglages` | 34 | - |
| `modeles` | 38 | - |
| `dossiers` | 42 | - |
| `ecrire_dossiers` | 48 | - |
| `nom_collection` | 53 | Nom stable d'une collection : nom du dossier nettoyé + 8 caractères d'empreinte du chemin absolu. |
| `dossier_collection` | 60 | - |
| `journaliser` | 64 | Ajoute une ligne à data/journal.jsonl. Ne lève jamais. |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
