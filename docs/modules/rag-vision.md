# Module `rag/vision.py`

OCR tesseract, puis modèle de vision si actif.

Module vision : image -> {texte, description, modele}. Tesseract d'abord (CPU), modèle de vision si activé.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `ocr` | 10 | - |
| `_analyser` | 17 | - |
| `lire` | 38 | Rend {texte, description, modele}. Un échec du modèle garde l'OCR et note l'erreur dans le journal. |
| `unite_texte` | 64 | Texte d'unité au format imposé. Avec vision_toujours, l'OCR et le texte du modèle sont gardés tous deux. |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
