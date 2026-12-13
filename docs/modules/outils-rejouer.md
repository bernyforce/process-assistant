# Module `outils/rejouer.py`

Contrôles rejouables par phase, verdict attendu.

Rejeu des preuves légères de chaque phase. Usage : python outils/rejouer.py [N|tout] [--complet]
Chaque phase a un verdict officiel attendu (PASS ou PARTIEL, lu dans 00-DIRECTION/phase-N-verdict.md). Le rejeu mesure,
déclare ce qu'il obtient et compare. Code 0 seulement si TOUTES les phases rejouées obtiennent PASS ; code 1 si au moins une est PARTIEL ou FAIL (le détail par phase reste dans le JSON). Écrit preuves/rejeu-<date>.json.

## Fonctions

| Fonction | Ligne | Rôle |
|---|---|---|
| `run` | 22 | - |
| `crit` | 27 | - |
| `p0` | 31 | - |
| `p1` | 46 | - |
| `p2` | 51 | - |
| `p3` | 62 | - |
| `p3b` | 70 | - |
| `p6` | 75 | Phase 6 en léger : exporter l'index dans une archive, puis vérifier avec gitleaks qu'aucun secret ne part. |
| `main` | 89 | - |

## Changer de modèle

Sans objet : ce module n'appelle aucun modèle.

[Retour à l'index](../index.md)
