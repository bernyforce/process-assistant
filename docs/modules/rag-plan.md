# Module `rag/plan.py`

DÉTERMINANT : plan numéroté sourcé, version Odoo/NKS par date, clarification, refus.

Module plan : objectif en texte libre -> plan pas à pas numéroté et sourcé (fichier, page).
Ajouts au RAG de référence : version Odoo/NKS selon la date, question de clarification, refus hors corpus.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `cite_province` | 17 | Vrai si la question nomme une province : Québec/Quebec/québec, Ontario, QC (mot entier, toute casse), |
| `langue` | 29 | Devine la langue de la question (fr ou en) pour répondre dans la même langue. |
| `date_question` | 36 | Date ISO écrite dans la question, sinon --date, sinon RAG_DATE, sinon aujourd'hui. |
| `entete_fichier` | 42 | Lit l'en-tête de version (système, début, fin) sur la première page indexée du fichier. |
| `en_vigueur` | 58 | Vrai si le document est valable au jour donné (dates ISO, comparées comme du texte). |
| `filtrer_version` | 66 | Retire les passages des documents qui ne sont pas en vigueur au jour demandé ; ajoute r['systeme']. |
| `_racines` | 79 | Racines de 5 lettres, sans accents, des mots d'au moins 4 lettres hors mots vides. |
| `clarification` | 85 | Rend une question de précision si la réponse dépend de la province et que la question ne la donne pas. |
| `_refus` | 108 | - |
| `construire` | 112 | Plan numéroté à partir des passages déjà filtrés. Chaque étape finit par [n]. |
| `planifier` | 148 | Point d'entrée du module : date du jour de référence, recherche, filtre de version, puis plan. |

## Changer de modèle

Dans `modeles.yaml`, changer la ligne `modele:` du bloc concerné (et `base_url:` si le serveur change). Rien d'autre.

[Retour à l'index](../index.md)
