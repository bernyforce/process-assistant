# Module `rag/extraction.py`

Lecture PDF, Word, PowerPoint, images (OCR) en unités {fichier, page}.

Module extraction : fichier -> unités {relatif, page, type, texte}.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `_u` | 10 | - |
| `_unite_image` | 14 | - |
| `extraire` | 21 | Rend la liste des unités du fichier. Lève une exception si le fichier est illisible. |
| `_pdf` | 45 | - |
| `_docx` | 69 | - |
| `_pptx` | 82 | - |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
