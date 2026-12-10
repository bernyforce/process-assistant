# Verdict phase 3 (vérificateur indépendant, 2026-12-10)

- [x] ./rejouer.sh 3 : PASS
- [x] recalcul indépendant : fidélité 1.0 (34), citations 1.0 (34), refus 1.0 (8), clarification 1.0 (4), identique à metriques.json
- [x] mauvaise version = 0 ; --date 2027-04-15 cite POS-CSH-004 NKS ; --date 2026-12-10 cite POS-CSH-003 Odoo
- [x] question congés managers : refus=true, aucune source

Faiblesses : jeu d'or et corpus écrits par le même agent ; le champ fidele de resultats.jsonl vient du pipeline, j'ai relu 5 réponses à la main (Q21, Q10, Q26, Q42, Q04) : cohérentes avec leurs sources ; corpus fictif de petite taille (9 fichiers, 46 questions).

VERDICT : PASS
