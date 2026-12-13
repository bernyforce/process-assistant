# Module `rag/cockpit.py`

Cockpit web HTMX : onglet Question (plan) et onglet Modèles (état, bascule).

Cockpit : question + gestion des modèles par rôle. Bibliothèque standard, HTMX local, 127.0.0.1 seulement.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `fichier_journal` | 21 | - |
| `journaliser_modele` | 25 | Ajoute {horodatage, role, modele, action, qui}. Ne lève jamais. |
| `evenements` | 38 | - |
| `actif_le` | 51 | Dernier événement « bascule » par rôle, à la date donnée ou avant (ISO). Rend {role: modele}. |
| `_req` | 61 | Rend (code, json/None). Code 0 si le serveur ne répond pas. |
| `_racine_url` | 79 | - |
| `_port` | 83 | - |
| `type_serveur` | 87 | ollama (route /api/ps), routeur llama-server (POST /models/unload existe) ou simple. |
| `_rss_port` | 97 | - |
| `etat_role` | 108 | - |
| `possibilites` | 133 | {charger: raison/None, decharger: raison/None} ; None = permis, texte = bouton désactivé avec la raison. |
| `agir` | 143 | charger / decharger / redemarrer. Rend (ok, message). Jamais de kill ni de sudo. |
| `basculer` | 175 | Change `modele:` du bloc du rôle dans modeles.yaml (commentaires conservés), sauvegarde horodatée avant. |
| `page` | 231 | Page HTML du cockpit : sélecteur de thème, onglets Question et Modèles chargés par HTMX. |
| `fragment_question` | 245 | - |
| `fragment_modeles` | 259 | - |
| `fragment_actif` | 284 | - |
| `Gestionnaire` | 289 | - |
| `servir` | 340 | - |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
