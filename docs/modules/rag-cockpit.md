# Module `rag/cockpit.py`

Cockpit web HTMX : onglet Question (plan) et onglet Modèles (état, bascule).

Cockpit : question + gestion des modèles par rôle. Bibliothèque standard, HTMX local, 127.0.0.1 seulement.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `fichier_journal` | 22 | - |
| `journaliser_modele` | 26 | Ajoute {horodatage, role, modele, action, qui}. Ne lève jamais. |
| `evenements` | 39 | - |
| `actif_le` | 52 | Dernier événement « bascule » par rôle, à la date donnée ou avant (ISO). Rend {role: modele}. |
| `_req` | 62 | Rend (code, json/None). Code 0 si le serveur ne répond pas. |
| `_racine_url` | 80 | - |
| `_port` | 84 | - |
| `type_serveur` | 88 | ollama (route /api/ps), routeur llama-server (POST /models/unload existe) ou simple. |
| `_rss_port` | 98 | - |
| `etat_role` | 109 | - |
| `possibilites` | 134 | {charger: raison/None, decharger: raison/None} ; None = permis, texte = bouton désactivé avec la raison. |
| `agir` | 144 | charger / decharger / redemarrer. Rend (ok, message). Jamais de kill ni de sudo. |
| `basculer` | 176 | Change `modele:` du bloc du rôle dans modeles.yaml (commentaires conservés), sauvegarde horodatée avant. |
| `page` | 232 | Page HTML du cockpit : sélecteur de thème, onglets Question et Modèles chargés par HTMX. |
| `fragment_question` | 248 | - |
| `fragment_modeles` | 262 | - |
| `fragment_actif` | 287 | - |
| `Gestionnaire` | 292 | - |
| `servir` | 350 | - |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
