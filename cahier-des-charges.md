# Cahier des charges : Process Assistant

## Exigences fonctionnelles
| ID | Exigence | Métrique mesurable | Seuil pilote |
|---|---|---|---|
| F1 | Plan pas à pas depuis un objectif en texte libre (EN ou FR) | questions du jeu de test qui donnent un plan numéroté | ≥ 95 % |
| F2 | Chaque étape cite document et page avec lien SharePoint | étapes avec citation exacte | ≥ 95 % |
| F3 | Refus « non couvert par nos documents » | refus corrects sur questions hors corpus | ≥ 90 % |
| F4 | Question de précision quand le site ou la province change la réponse | cas ambigus du jeu de test traités par une question | ≥ 80 % |
| F5 | Respect des permissions SharePoint | documents montrés sans droit d'accès | 0 |
| F6 | Synchro SharePoint (ajout, modification, retrait) | délai entre changement et index à jour | ≤ 15 min |
| F7 | Lecture PDF, Word, tableaux et texte dans les images (OCR) | pages du corpus fictif lues | 100 % |
| F8 | Écran du responsable avec approbation et historique | processus publiés sans approbation | 0 |
| F9 | Version par système et date d'effet (Odoo, NKS) | réponses sur la mauvaise version au jour J | 0 |
| F10 | Rapport de préparation NKS | documents citant encore Odoo, listés par responsable | 100 % détectés sur le corpus fictif |
| F11 | Cocher, enregistrer, imprimer, exporter en PDF | export PDF valide | 100 % |
| F12 | Avis pouce haut ou bas par réponse | avis enregistrés et visibles dans l'admin | 100 % |

## Objectifs d'affaires (cibles proposées, à fixer sur une base de référence)
| Objectif | Mesure | Cible |
|---|---|---|
| Trouver « comment faire » | temps médian | < 1 min |
| Moins de questions routinières aux gestionnaires et au PMO | volume mensuel | -70 % |
| Révéler les documents manquants | rapport de lacunes | 1 par mois |
| Bascule NKS | bonnes versions actives le jour J | 100 % |

## Exigences non fonctionnelles
- Temps de réponse p95 ≤ 8 s sur le jeu de test.
- Interface utilisable sur téléphone (largeur 360 px sans défilement horizontal).
- Aucun secret dans le dépôt : gitleaks code 0.

Version 1, 2026-12-10. Statut : initialisation.
