# Module `rag/reclassement.py`

Reclassement optionnel (reranker).

Module reclassement : réordonne les meilleurs candidats par un reranker (rôle « reranker » de modeles.yaml).
Sans bloc actif, ou en cas d'échec du serveur, l'ordre d'entrée est conservé (repli sûr, erreur journalisée).

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `actif` | 6 | - |
| `reclasser` | 11 | Rend la liste des candidats triée par score décroissant du reranker (tri stable). |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
