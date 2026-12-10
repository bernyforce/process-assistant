# Vidéo explicative : le Process Assistant

Ce fichier est la source unique de la vidéo. `fabriquer.sh` le lit et refait tout : narration, images, sous-titres, montage.
Format de chaque scène : un titre `## Scène N : ...`, puis les lignes `Commande`, `Preuve`, `Images` et le bloc `Narration`.
Les images sont réelles : pages de `docs/` capturées par Playwright, commandes rejouées pour de vrai, captures de `preuves/captures/`.
Les chiffres sont ceux des fichiers de verdict de `00-DIRECTION/`.

## Scène 1 : Phase 0, le corpus fictif et le jeu d'or
Commande : `./rejouer.sh 0`
Preuve : PASS. 9 fichiers inventés (PDF, PDF scanné, Word, image), 46 questions d'or en 4 catégories.
Images: page:docs/index.html ; page:docs/phases/phase-0.html ; cmd:find corpus-fictif -type f | sort ; img:preuves/captures/structure-fichiers.png
Narration:
Voici le Process Assistant. C'est un outil qui transforme un objectif, par exemple fermer la caisse, en plan numéroté, étape par étape.
Chaque étape cite le document d'où elle vient, avec le nom du fichier et le numéro de page.
Pour construire sans toucher aux vraies données, j'ai inventé une entreprise fictive, Maplewood Auto Recycling. Ses documents imitent un dossier SharePoint : des PDF, un PDF scanné, des fichiers Word et une photo d'écran, en anglais et en français.
Il y a neuf documents en tout : ressources humaines, sécurité dans la cour, caisse et achats.
J'ai aussi écrit un jeu d'or. C'est une liste de quarante-six questions avec la bonne réponse, fixée avant toute mesure. Elle contient des questions simples, des questions qui dépendent de la date, des questions ambiguës, et des questions hors sujet. Verdict officiel de la phase zéro : PASS.

## Scène 2 : Phase 1, le module plan
Commande : `.venv/bin/python -m unittest discover -s tests`
Preuve : PASS. Suite complète de tests, code 0.
Images: page:docs/phases/phase-1.html ; page:docs/phases/phase-1.html@700 ; img:preuves/captures/cmd-tests.png
Narration:
Phase un : le module plan.
Je réutilise le code d'un projet de référence déjà mesuré. Il lit les documents, les découpe, et retrouve les passages utiles. Je n'ai ajouté qu'un seul module, qui s'appelle plan.
Ce module fait quatre choses. Il demande au modèle un plan numéroté, où chaque étape se termine par un numéro de source. Il refuse de répondre quand aucun document ne parle du sujet. Il pose une question quand la réponse dépend de la province. Et il choisit la bonne version d'une procédure selon la date.
Pour la date, chaque document porte une ligne en tête de page : le système concerné et la période où il est en vigueur.
Les tests unitaires vérifient ces quatre règles. Ils passent tous, avec le code de sortie zéro, c'est-à-dire le signal qu'une commande a réussi sans erreur. Verdict officiel : PASS.

## Scène 3 : Phase 2, brancher le dossier SharePoint
Commande : `./rag.sh connect corpus-fictif/SharePoint` puis `./rag.sh update`
Preuve : PASS. 9 fichiers indexés, 0 illisible, 14 passages ; un second update ne traite rien.
Images: page:docs/phases/phase-2.html ; img:preuves/captures/cmd-connect.png ; img:preuves/captures/cmd-update.png ; cmd:./rag.sh update
Narration:
Phase deux : brancher le dossier.
Une seule commande branche un dossier : rag point sh connect, suivie du chemin. Ensuite, la commande update lit chaque fichier et l'ajoute à l'index.
Pour les documents scannés, l'outil Tesseract lit le texte dans l'image. On appelle ça la reconnaissance de caractères.
Résultat : neuf fichiers indexés, aucun illisible, et quatorze passages, un par page.
Quand je relance update, rien n'est retraité, car aucun fichier n'a changé. Vous le voyez à l'écran : zéro fichier traité.
C'est la clé du projet. Pour passer aux vrais documents, il suffira de débrancher le dossier fictif et de brancher le vrai. Verdict officiel : PASS.

## Scène 4 : Phase 3, des plans sourcés
Commande : `./rag.sh ask "How do I close the cash register?" --date 2027-04-15`
Preuve : PASS. Odoo avant le 1er avril 2027, NKS après ; clarification ; refus.
Images: img:preuves/captures/cmd-ask-plan-odoo.png ; img:preuves/captures/cmd-ask-plan-nks.png ; img:preuves/captures/cmd-clarification.png ; img:preuves/captures/cmd-refus.png
Narration:
Phase trois : voir les plans pour de vrai.
Je demande comment fermer la caisse, à la date d'aujourd'hui. Le plan suit la procédure Odoo : un fonds de caisse de deux cents dollars, et une signature du gérant au-delà de dix dollars d'écart.
Je pose la même question, mais au quinze avril deux mille vingt-sept. Cette fois, le plan suit la procédure NKS, entrée en vigueur le premier avril. Le fonds de caisse passe à deux cent cinquante dollars.
Ensuite, je demande quels formulaires d'impôt remplit un nouvel employé. La réponse dépend de la province, alors l'assistant demande : Québec ou Ontario ?
Enfin, je demande la politique de vacances des gérants. Aucun document n'en parle. L'assistant répond : non couvert par nos documents. Il n'invente rien.

## Scène 5 : Phase 3, la mesure
Commande : `./rejouer.sh 3`
Preuve : PASS. Fidélité 1,0 ; citations exactes 1,0 ; refus 1,0 ; clarification 1,0 ; plan numéroté 1,0 ; 0 mauvaise version ; p95 5,4 s.
Images: page:docs/phases/phase-3.html ; img:preuves/captures/cmd-metriques.png ; cmd:./rejouer.sh 3
Narration:
Quelques exemples ne suffisent pas. Je mesure sur les quarante-six questions du jeu d'or.
Un second modèle sert de juge. Il vérifie que chaque réponse reste fidèle aux passages cités.
Une citation compte comme exacte seulement si le fichier et la page sont les bons.
Les seuils fixés au départ étaient de quatre-vingt-dix pour cent pour la fidélité et les refus, et de quatre-vingt-quinze pour cent pour les citations.
Résultat mesuré : un sur un partout. Fidélité, citations exactes, refus, clarifications et plans numérotés. Aucune mauvaise version choisie. Le temps de réponse reste sous cinq secondes et demie dans quatre-vingt-quinze pour cent des cas.
Attention : le corpus est petit et inventé. Sur les vrais documents, il faudra refaire cette mesure. Verdict officiel : PASS.

## Scène 6 : Phase 3b, le cockpit
Commande : `./rag.sh serve`
Preuve : PASS. Onglets Question et Modèles, cinq thèmes, lisible sur téléphone.
Images: clip: ; img:preuves/captures/cockpit-question.png ; img:preuves/captures/cmd-modele-une-ligne.png
Narration:
Phase trois b : le cockpit. C'est une page web locale, sans installation de plus.
L'onglet Question donne le plan et ses sources. L'onglet Modèles montre chaque modèle, s'il répond, et la mémoire utilisée.
Vous voyez aussi les cinq thèmes : Windows quatre-vingt-dix-huit, XP, Mac, Mint et Void.
Changer de modèle tient en une ligne. Le fichier modeles point yaml est un simple fichier texte de réglages, avec un bloc par rôle. Il suffit de changer la ligne modèle du bloc réponse. Le cockpit sait le faire lui-même : il sauvegarde le fichier, change la ligne, et note la bascule dans le journal. Verdict officiel : PASS.

## Scène 7 : Phase 4, l'explicabilité
Commande : `python3 outils/docs_pa.py --verif`
Preuve : carte des fichiers complète, liens internes valides, 29 pages HTML en 5 thèmes.
Images: page:docs/carte-des-fichiers.html ; page:docs/phases/phase-4.html ; cmd:python3 outils/docs_pa.py --verif ; page:README.html
Narration:
Phase quatre : tout expliquer.
Le dépôt, c'est le dossier du projet, conservé sur GitHub avec tout son historique. La carte des fichiers dit à quoi sert chacun de ses fichiers. Un contrôle compare cette carte à la liste réelle des fichiers enregistrés dans le dépôt. Rien ne manque.
Chaque phase a sa page, avec le bout de code qui décide, retrouvé directement dans le code source, pour qu'il ne soit jamais périmé.
Le README, la page d'accueil du projet, donne l'installation pas à pas et un badge pour ouvrir le carnet dans Google Colab. Colab est un service gratuit de Google qui exécute du code en ligne, avec une carte graphique. Le carnet installe tout comme sur une machine neuve, puis rejoue chaque phase.
En le faisant tourner, j'ai trouvé un vrai défaut : le fichier des dépendances fixait deux versions de la bibliothèque d'images Pillow. Je l'ai corrigé, puis j'ai relancé. Le carnet a ensuite tourné en entier dans le vrai Colab, sur une carte graphique T4.

## Scène 8 : Phase 6, la migration
Commande : `git clone ... && ./install.sh && ./rejouer.sh tout`
Preuve : clone neuf 48895bb, install.sh PASS, 6 phases PASS (preuves/phase-6/migration.log).
Images: page:docs/phases/phase-6.html ; cmd:cat preuves/phase-6/migration.log
Narration:
Phase six : la migration.
Je clone le dépôt, c'est-à-dire que j'en télécharge une copie complète, dans un dossier neuf, en dehors de mon espace de travail. C'est ce qui se passera sur une autre machine.
Je lance le script d'installation : il répond PASS. Puis je lance le rejeu complet. Le rejeu branche tout seul le corpus fictif, indexe les documents, et compare chaque mesure au verdict de la phase.
Les six phases rejouées donnent PASS, en moins de quarante secondes. Le journal que vous voyez est celui de cette migration.
Pour une autre machine, il restera seulement à démarrer les serveurs de modèles, comme le décrit le README.

## Scène 9 : Ce qu'il reste à faire
Commande : `./rag.sh connect "<dossier des vrais documents>"`
Preuve : REJOUER.md, section Passer aux vrais documents.
Images: page:README.html ; page:docs/index.html
Narration:
Pour finir, ce qu'il reste à faire tient en deux gestes.
D'abord, déposer les vrais documents SharePoint dans un dossier, puis le brancher avec rag point sh connect, et lancer update.
Ensuite, migrer vers la machine cible : cloner, installer, rejouer.
Un conseil : écrivez un jeu d'or sur les vrais documents, et refaites la mesure avant de faire confiance aux plans.
Chaque phase a été vérifiée par un agent distinct, qui a rejoué les contrôles lui-même. Tout le détail est dans le fichier REJOUER et dans la documentation du dépôt. Merci de votre attention.
