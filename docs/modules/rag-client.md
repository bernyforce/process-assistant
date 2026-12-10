# Module `rag/client.py`

Seul module qui parle aux serveurs de modèles (API compatible OpenAI).

Client unique compatible OpenAI pour tous les rôles (reponse, embeddings, vision).

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `bloc` | 11 | - |
| `_post` | 18 | - |
| `chat` | 43 | Rend le texte de la réponse. opts : temperature, max_tokens, chat_template_kwargs, etc. |
| `embeddings` | 52 | Rend une liste de vecteurs (un par texte, même ordre). |
| `rerank` | 60 | Rend une liste de scores de pertinence (un par document, même ordre) via la route /rerank. |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
