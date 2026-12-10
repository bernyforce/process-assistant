# Module `rag/cli.py`

Commandes de la CLI ; `ask --date` appelle le module plan.

Module cli : connect, disconnect, update, status, ask, search, serve, export, import.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `_sortie` | 16 | - |
| `cmd_connect` | 21 | - |
| `cmd_disconnect` | 35 | - |
| `_embeddings_par_lots` | 50 | - |
| `_meta_conflit` | 57 | Rend un message si la meta de la collection diffère du bloc embeddings, sinon None. |
| `_maj_collection` | 80 | - |
| `cmd_update` | 134 | - |
| `cmd_status` | 158 | - |
| `cmd_search` | 174 | - |
| `cmd_ask` | 185 | - |
| `cmd_serve` | 197 | - |
| `_sha` | 203 | - |
| `cmd_export` | 207 | - |
| `cmd_import` | 228 | - |
| `main` | 272 | - |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
