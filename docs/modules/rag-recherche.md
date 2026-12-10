# Module `rag/recherche.py`

Recherche hybride cosinus + BM25, fusion RRF.

Module recherche : hybride cosinus + BM25 (FTS5), fusion RRF (k=60), sur toutes les collections.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `_requete_fts` | 13 | - |
| `chercher` | 18 | Rend une liste de « resultat » triée par score RRF décroissant (au plus top_k). |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
