# Module `rag/reponse.py`

Réponse citée du RAG de référence (gardée, texte de refus commun).

Module réponse : réponse citée [n] ou refus.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `repondre` | 10 | Rend {texte, refus, sources}. Refus si rien n'est trouvé ou si le cosinus max est sous le seuil. |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
