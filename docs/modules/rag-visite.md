# Module `rag/visite.py`

Fichier du projet.

Visite guidée du cockpit : route /visite, vidéos en lecture seule, liste blanche de tests.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `script_terminal` | 84 | Script AppleScript : nouvelle fenêtre Terminal dans le dépôt, commande posée à l'invite (print -z), non exécutée. |
| `osascript` | 91 | Lance osascript. Remplaçable dans les tests (visite.osascript = ...). |
| `ouvrir_terminal` | 96 | Ouvre Terminal avec la commande n° index de la carte. KeyError/IndexError si hors table. |
| `origine_ok` | 102 | Host et Origin (si présente) doivent être 127.0.0.1:8765 ou localhost:8765. |
| `titre_phase` | 121 | Nom court de la phase, lu dans le titre de docs/phases/phase-N.md. Chaîne vide si absent. |
| `lien_notebook` | 130 | Lien local (servi en lecture seule par /visite/notebook/) et lien Colab vers le même chemin sur main. |
| `video_complete` | 142 | - |
| `video` | 147 | Chemin de la vidéo d'une brique : -anime.mp4 d'abord, sinon .mp4. None si absente. |
| `video_phase` | 161 | Vidéo de démo d'une phase (p dans ORDRE_PHASES). None si absente ou phase inconnue. |
| `video_phases_complet` | 169 | - |
| `phases_videos` | 175 | Section « Vidéos des phases » : 0, 1, 2, 3, 3b, 4, 5, 6 puis la complète. video None si absente. |
| `_videos` | 183 | (vidéo affichée, ancienne vidéo) d'une carte : la démo de phase remplace l'animée si elle existe. |
| `cartes` | 195 | - |
| `tester` | 209 | Lance la commande de la liste blanche pour cette clé. KeyError si la clé est inconnue. |
| `get` | 225 | Traite un GET /visite... Renvoie True si la route est connue. |
| `envoyer_video` | 264 | Envoi en lecture seule avec prise en charge de Range (nécessaire au lecteur HTML5). |
| `post` | 297 | POST /visite/tester avec cle=<clé>. Clé hors liste blanche : 400. |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
