# Module `outils/gen_corpus.py`

DÉTERMINANT : fabrique le corpus SharePoint 100 % fictif.

Génère le corpus SharePoint 100 % fictif (entreprise inventée « Maplewood Auto Recycling »).
Usage : .venv/bin/python outils/gen_corpus.py [dossier]   (défaut : corpus-fictif/SharePoint)
Dépendances : python-docx, pillow, soffice (LibreOffice) pour Word -> PDF.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `_docx` | 94 | - |
| `_police` | 107 | - |
| `_scan` | 114 | Page « scannée » : texte sur fond gris, points de bruit, légère rotation et flou. |
| `main` | 137 | Fabrique les 9 documents fictifs dans le dossier demandé (efface d'abord ce dossier). |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
