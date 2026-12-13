# Module `rag/source.py`

Fichier du projet.

Sources cliquables : GET /source sert un fichier d'un dossier connecté, POST /source/ouvrir l'ouvre dans l'app du Mac.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `racines` | 15 | - |
| `resoudre` | 19 | Chemin réel du fichier `f` (relatif à un dossier connecté, ou absolu). |
| `lien` | 36 | Lien HTML vers la source : PDF ou image dans un nouvel onglet, autre format ouvert dans l'app du Mac. |
| `ouvrir_mac` | 48 | Lance `open <fichier>`. Remplaçable dans les tests. |
| `get` | 53 | - |
| `post` | 67 | - |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
