# Module `rag/visite.py`

Fichier du projet.

Visite guidée du cockpit : route /visite, vidéos en lecture seule, liste blanche de tests.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `lien_notebook` | 68 | Lien local (servi en lecture seule par /visite/notebook/) et lien Colab vers le même chemin sur main. |
| `video` | 73 | Chemin de la vidéo d'une brique : -anime.mp4 d'abord, sinon .mp4. None si absente. |
| `cartes` | 82 | - |
| `tester` | 90 | Lance la commande de la liste blanche pour cette clé. KeyError si la clé est inconnue. |
| `get` | 106 | Traite un GET /visite... Renvoie True si la route est connue. |
| `envoyer_video` | 137 | Envoi en lecture seule avec prise en charge de Range (nécessaire au lecteur HTML5). |
| `post` | 170 | POST /visite/tester avec cle=<clé>. Clé hors liste blanche : 400. |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
