# Vérification vidéo indépendante (Antigravity / Gemini, tour 2)

Sources vérifiées : `preuves/phase-5/planches/scene-01.jpg` à `scene-09.jpg`, `preuves/phase-5/planches/chapitres.json`, `docs/video/sous-titres.srt`, `docs/video/script.md`, `preuves/phase-5/controles.json`, `00-DIRECTION/phase-0-verdict.md` à `phase-3b-verdict.md`, `00-DIRECTION/phase-4-report.md`, `preuves/phase-3/metriques.json`, `preuves/phase-6/migration.log`, `preuves/colab/colab-reel.md`, `docs/index.md`, `cahier-des-charges.md`, `README.html`.

| Élément | Scène | Présent | Remarque |
|---|---|---|---|
| Scène Phase 0 (corpus fictif et jeu d'or) | 1 | OUI | `0,0` à `58,07 s` ; `docs/index.html`, `docs/phases/phase-0.html`, terminal réel `find corpus-fictif` (9 fichiers, code 0), `structure-fichiers.png`. |
| Scène Phase 1 (module plan) | 2 | OUI | `58,07` à `107,53 s` ; `docs/phases/phase-1.html` (haut et défilé `@700`) et `cmd-tests.png` (`Ran 32 tests`, `OK`). |
| Scène Phase 2 (brancher le dossier SharePoint) | 3 | OUI | `107,53` à `151,57 s` ; `docs/phases/phase-2.html`, `cmd-connect.png`, `cmd-update.png` et terminal réel `./rag.sh update` (`traites: 0`, `passages: 14`, code 0). |
| Scène Phase 3 (plans sourcés) | 4 | OUI | `151,57` à `191,37 s` ; 4 sorties terminal réelles (Odoo, NKS, clarification province, refus hors corpus). |
| Scène Phase 3 (mesure) | 5 | OUI | `191,37` à `241,65 s` ; `docs/phases/phase-3.html`, `cat preuves/phase-3/metriques.json` et terminal réel `./rejouer.sh 3` (`PASS`, code 0). |
| Scène Phase 3b (cockpit) | 6 | OUI | `241,65` à `280,41 s` ; clip du cockpit (images 1 à 4, thèmes Mac et 98), `cockpit-question.png` (images 5 à 8) et `cmd-modele-une-ligne.png` (`grep modeles.yaml`, images 9 à 12). La capture étroite `cockpit-modeles.png` a bien été retirée. |
| Scène Phase 4 (explicabilité) | 7 | OUI | `280,41` à `340,08 s` ; `docs/carte-des-fichiers.html`, `docs/phases/phase-4.html`, terminal réel `python3 outils/docs_pa.py --verif` (`PASS 29 pages`, code 0) et `README.html`. |
| Scène Phase 6 (migration) | 8 | OUI | `340,08` à `382,68 s` ; `docs/phases/phase-6.html` et terminal réel `cat preuves/phase-6/migration.log` (`clone 48895bb`, 6 phases `PASS`, `rc_rejouer=0`). |
| Scène finale (ce qu'il reste à faire) | 9 | OUI | `382,68` à `415,44 s` ; `README.html` et `docs/index.html`. |
| Images réelles et lisibles (docs, terminal, cockpit) | 1 à 9 | OUI | Toutes les images sont réelles et lisibles (`luminance_toutes_sup_20: true`). Le badge Colab de `README.html` s'affiche comme une vraie image graphique cliquable dans les scènes 7 (images 10 à 12) et 9 (images 1 à 6), et la scène 6 ne contient plus de capture verticale écrasée. |
| Plan numéroté avec sources fichier et page | 4, 6 | OUI | Scène 4 images 1 à 3 (`POS-CSH-003 Cash Closing Odoo.pdf`, pages 1 et 2) et scène 6 images 5 à 8 (`Plan (2026-12-10)`, 5 étapes numérotées et sources). |
| Version NKS sélectionnée par date | 4 | OUI | Scène 4 images 4 à 6 : `--date 2027-04-15` cite `POS-CSH-004 Cash Closing NKS.pdf`, pages 1 et 2, fonds de caisse `250 dollars`. |
| Clarification | 4 | OUI | Scène 4 images 7 à 9 : `Which province is your site in: Quebec or Ontario?` avec source `HR-ONB-001 Employee Onboarding Procedure.pdf, page 2`. |
| Refus hors corpus | 4 | OUI | Scène 4 images 10 à 12 : `Not covered by our documents. / Non couvert par nos documents.` sans source. |
| Onglet Modèles | 6 | OUI | Scène 6 images 2 à 4 du clip vidéo, lisibles en thèmes Mac et 98 : cartes `reponse`, `embeddings` (`répond`, `chargé`, `0.89 Go`) et `vision`. |
| Carte des fichiers | 7 | OUI | Scène 7 images 1 à 3 : `docs/carte-des-fichiers.html` lisible (colonnes Fichier et Rôle). |
| Exactitude de tous les chiffres par rapport aux preuves | 1 à 9 | OUI | 9 documents, 46 questions, 0 illisible, 14 passages, 0 fichier retraité, 200 $ / 10 $ (Odoo), 1er avril 2027 / 250 $ (NKS), seuils 90 % et 95 %, scores `1,0` partout, 0 mauvaise version, p95 `5,4464 s` (< 5,5 s), 29 pages HTML, conflit deux versions Pillow et exécution Colab T4, 6 phases `PASS` en 37 s (< 40 s) : tout correspond aux preuves. |
| Compréhension débutant (chaque terme technique expliqué) | 1 à 9 | OUI | Jeu d'or (ST 8), code de sortie zéro (ST 22), Tesseract / reconnaissance de caractères (ST 27-28), modèle juge (ST 49-50), temps de réponse sous 5,5 s dans 95 % des cas (ST 56), cockpit (ST 61), `modeles.yaml` (ST 66), dépôt (ST 71), carte des fichiers et liste réelle sans jargon git (ST 72-73), README (ST 76), Google Colab (ST 77), Pillow (ST 79) et cloner le dépôt (ST 83) sont tous expliqués simplement. |
| Durée entre 180 et 600 s et sous-titres présents | Toutes | OUI | `controles.json` : durée `415,44 s` (`duree_entre_180_et_600: true`), `h264` `1920x1080`, `piste_sous_titres: true`, 97 sous-titres alignés aux 9 chapitres jusqu'à `414,44 s` (écart `1,0 s`), `ffprobe_sans_sortie: true`, verdict `PASS`. |

## Écarts
Aucun.

VERDICT_GEMINI CONFORME
