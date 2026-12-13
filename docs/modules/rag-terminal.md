# Module `rag/terminal.py`

Fichier du projet.

Terminal intégré à /visite : ttyd sur 127.0.0.1 seulement, lancé et arrêté avec le serveur.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `commande` | 20 | Ligne ttyd : écoute 127.0.0.1, chemin de base secret, écriture permise, arguments d'URL passés au script, origine vérifiée. |
| `ecoute` | 26 | - |
| `demarrer` | 32 | Lance ttyd si le port est libre. Renvoie le processus, ou None (déjà lancé, ou ttyd absent). |
| `arreter` | 44 | - |
| `base` | 53 | Base de l'URL du terminal avec le jeton, ou None si ttyd n'a pas été lancé par ce serveur. |
| `url` | 58 | - |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
