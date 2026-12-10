# Document cadre : Process Assistant

## But
Je construis un assistant qui lit les documents de processus dans SharePoint et donne à chaque employé un plan pas à pas, avec la source de chaque étape.

## Nature du projet
C'est un projet test. Les documents SharePoint utilisés sont fictifs.
La source est la fiche « Process Assistant - Project Overview ».

## Problème
Les processus sont écrits, mais dispersés dans beaucoup de fichiers PDF et Word.
Les employés demandent au gestionnaire au lieu de chercher, et les étapes varient d'un site à l'autre.

## Périmètre v1
- Inclus : boîte « que veux-tu faire ? » en anglais ou en français, plan numéroté et sourcé, discussion de suivi.
- Inclus : écran du responsable de processus (ajouter, modifier, approuver, retirer), synchro SharePoint, tableau de bord admin.
- Inclus : étiquette de système Odoo ou NKS avec date d'effet, pour la bascule d'avril 2027.
- Exclu : agir dans Odoo, NKS ou le POS. L'assistant guide, les gens font le travail.

## Utilisateurs
| Groupe | Besoin |
|---|---|
| Personnel de cour et de site | procédures quotidiennes, souvent sur téléphone |
| Gestionnaires | tâches rares, approbations, audits |
| Centre d'appels et acheteurs | réponse juste pendant l'appel |
| Siège (Finances, RH, TI) | processus entre services |
| Nouveaux employés | apprendre la bonne façon de faire |
| Responsables de processus et PMO | administration et lacunes |

## Accès
Une seule appli web HTML avec authentification unique Microsoft 365, publiée en onglet Teams, en composant SharePoint et par URL directe.

## Rôles
Propriétaire : Bernard Feugang Noussi. Planificateur-vérificateur : Claude Opus 5.5. Exécutant : agent distinct mandaté par fichier.

Version 1, 2026-12-10. Statut : initialisation.
