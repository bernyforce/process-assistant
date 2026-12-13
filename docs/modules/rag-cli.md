# Module `rag/cli.py`

Commandes de la CLI ; `ask --date` appelle le module plan.

Module cli : connect, disconnect, update, status, ask, search, serve, export, import.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `_sortie` | 16 | - |
| `cmd_connect` | 21 | Branche un dossier : l'ajoute à dossiers.yaml avec un nom de collection stable. |
| `cmd_disconnect` | 37 | - |
| `_embeddings_par_lots` | 52 | - |
| `_meta_conflit` | 59 | Rend un message si la meta de la collection diffère du bloc embeddings, sinon None. |
| `_maj_collection` | 82 | Met à jour l'index d'un dossier branché et rend des compteurs (traités, inchangés, retirés...). |
| `cmd_update` | 139 | Indexe tous les dossiers branchés. Refuse (code 2) si le modèle d'embeddings a changé sans --full. |
| `cmd_status` | 164 | - |
| `cmd_search` | 180 | - |
| `cmd_ask` | 191 | - |
| `cmd_serve` | 203 | - |
| `_sha` | 209 | - |
| `cmd_export` | 213 | Met config, modèles, dossiers et index dans une archive tar.gz, avec un MANIFEST.json de SHA-256. |
| `cmd_import` | 236 | Réinstalle une archive d'export sur une autre machine. |
| `main` | 283 | - |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
