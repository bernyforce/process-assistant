# Module `outils/evaluer.py`

DÉTERMINANT : mesure fidélité, citations, refus, clarification, version.

Évaluateur du RAG. Usage : python outils/evaluer.py --jeu preuves/phase-0/jeu-or.csv --sortie <dossier>
Pour chaque question : `rag ask --json` (et `rag search --json` pour retrouver les passages cités).
Mesures : fidélité (juge Qwen4-35B, OUI/NON), citations exactes, refus, temps. Les variables RAG_* sont héritées.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `_rag` | 21 | - |
| `juger` | 28 | - |
| `citation_exacte` | 40 | Vrai si une des sources citées a le bon fichier ET la bonne page du jeu d'or. |
| `main` | 49 | - |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
