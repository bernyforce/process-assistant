# Plan par jalons : Process Assistant

| Jalon | But | Critère binaire de sortie | Preuve |
|---|---|---|---|
| J0 | Cadrer : corpus SharePoint fictif (PDF, Word, images), jeu de test ≥ 40 questions | corpus et jeu de test versionnés | preuves/j0/ |
| J1 | Ingestion et synchro (texte, tableaux, OCR) | 100 % des pages lues ; resynchro ≤ 15 min | preuves/j1/ |
| J2 | Plan sourcé et refus hors corpus | F1 ≥ 95 %, F2 ≥ 95 %, F3 ≥ 90 % | preuves/j2/ |
| J3 | Permissions et authentification M365 | F5 = 0 fuite | preuves/j3/ |
| J4 | Écran du responsable et versions Odoo/NKS | F8 = 0, F9 = 0 | preuves/j4/ |
| J5 | Interface web, Teams, SharePoint, téléphone | 3 points d'accès testés, 360 px sans défilement | preuves/j5/ |
| J6 | Admin, avis, rapport de lacunes et NKS | F10, F12 au vert | preuves/j6/ |
| J7 | Pilote et base de référence | mesures des objectifs d'affaires notées | preuves/j7/ |

Chaque jalon se ferme sur un PASS du vérificateur, rendu sur preuve machine.

Version 1, 2026-12-10. Statut : initialisation.
