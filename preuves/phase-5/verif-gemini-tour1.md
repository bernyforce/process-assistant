# Vérification vidéo indépendante (Antigravity / Gemini)

Sources vérifiées : `preuves/phase-5/planches/scene-01.jpg` à `scene-09.jpg`, `preuves/phase-5/planches/chapitres.json`, `docs/video/sous-titres.srt`, `docs/video/script.md`, `preuves/phase-5/controles.json`, `00-DIRECTION/phase-0-verdict.md` à `phase-3b-verdict.md`, `preuves/phase-3/metriques.json`, `preuves/phase-6/migration.log`, `docs/index.md`, `cahier-des-charges.md`, `README.html`.

| Élément | Scène | Présent | Remarque |
|---|---|---|---|
| Scène Phase 0 (corpus fictif et jeu d'or) | 1 | OUI | `0,0` à `58,07 s` ; `docs/index.html`, `docs/phases/phase-0.html`, `find corpus-fictif`, `structure-fichiers.png`. |
| Scène Phase 1 (module plan) | 2 | OUI | `58,07` à `107,79 s` ; `docs/phases/phase-1.html` (haut et défilé) et `unittest discover` (`32 tests`, `OK`). |
| Scène Phase 2 (brancher le dossier SharePoint) | 3 | OUI | `107,79` à `151,83 s` ; `docs/phases/phase-2.html`, `cmd-connect.png`, `cmd-update.png` et terminal `./rag.sh update`. |
| Scène Phase 3 (plans sourcés) | 4 | OUI | `151,83` à `191,63 s` ; 4 sorties terminal réelles (Odoo, NKS, clarification, refus). |
| Scène Phase 3 (mesure) | 5 | OUI | `191,63` à `241,91 s` ; `docs/phases/phase-3.html`, `cat preuves/phase-3/metriques.json` et `./rejouer.sh 3`. |
| Scène Phase 3b (cockpit) | 6 | OUI | `241,91` à `281,74 s` ; clip du cockpit (thèmes Mac et 98 visibles dans les vignettes), `cockpit-question.png`, `cockpit-modeles.png` et `grep modeles.yaml`. |
| Scène Phase 4 (explicabilité) | 7 | OUI | `281,74` à `321,94 s` ; `docs/carte-des-fichiers.html`, `docs/phases/phase-4.html`, `docs_pa.py --verif` (`PASS 29 pages`) et `README.html`. |
| Scène Phase 6 (migration) | 8 | OUI | `321,94` à `360,14 s` ; `docs/phases/phase-6.html` et `cat preuves/phase-6/migration.log`. |
| Scène finale (ce qu'il reste à faire) | 9 | OUI | `360,14` à `392,9 s` ; `README.html` et `docs/index.html`. |
| Images réelles et lisibles (docs, terminal, cockpit) | 1 à 9 | NON | Toutes les captures sont réelles (`luminance_toutes_sup_20: true`), mais `cockpit-modeles.png` (scène 6, images 7 à 9) est écrasé en bande verticale étroite peu lisible et `README.html` (scènes 7 et 9) affiche un badge Colab cassé en Markdown brut. |
| Plan numéroté avec sources fichier et page | 4, 6 | OUI | Scène 4 images 1 à 3 (`POS-CSH-003 Cash Closing Odoo.pdf`, pages 1 et 2) et scène 6 images 4 à 6 (`Plan (2026-12-10)` avec sources). |
| Version NKS sélectionnée par date | 4 | OUI | Scène 4 images 4 à 6 : `--date 2027-04-15` cite `POS-CSH-004 Cash Closing NKS.pdf`, pages 1 et 2, fonds de caisse `250 dollars`. |
| Clarification | 4 | OUI | Scène 4 images 7 à 9 : `Which province is your site in: Quebec or Ontario?` avec source `HR-ONB-001 Employee Onboarding Procedure.pdf, page 2`. |
| Refus hors corpus | 4 | OUI | Scène 4 images 10 à 12 : `Not covered by our documents. / Non couvert par nos documents.` sans source. |
| Onglet Modèles | 6 | OUI | Scène 6 images 2 et 3 du clip vidéo (lisibles, état et mémoire visibles) et images 7 à 9 en capture statique pleine page. |
| Carte des fichiers | 7 | OUI | Scène 7 images 1 à 3 : `docs/carte-des-fichiers.html` lisible (colonnes Fichier et Rôle). |
| Exactitude de tous les chiffres par rapport aux preuves | 1 à 9 | OUI | 9 fichiers, 46 questions, 0 illisible, 14 passages, 0 fichier retraité, 200 $ / 10 $ (Odoo), 1er avril 2027 / 250 $ (NKS), seuils 90 % et 95 %, scores 1,0 partout, 0 mauvaise version, p95 5,4464 s (< 5,5 s), 6 phases PASS en 37 s (< 40 s), 29 pages HTML : tout correspond aux preuves. |
| Compréhension débutant (chaque terme technique expliqué) | 1 à 9 | NON | Jeu d'or, OCR/Tesseract, modèle juge, p95, cockpit, carte des fichiers et Pillow sont bien expliqués, mais « code de sortie zéro », « modeles point yaml », « dépôt », « fichiers suivis par git », « Google Colab » et « cloner le dépôt » restent sans explication. |
| Durée entre 180 et 600 s et sous-titres présents | Toutes | OUI | `controles.json` : durée `392,9 s` (`duree_entre_180_et_600: true`), `h264` `1920x1080`, `piste_sous_titres: true`, 93 sous-titres jusqu'à `391,9 s` (écart `1,0 s`), `ffprobe_sans_sortie: true`, verdict `PASS`. |

## Écarts
- Scènes 7 et 9 (`README.html`, planches `scene-07.jpg` images 10-12 et `scene-09.jpg` images 1-6) : la narration annonce « un badge pour ouvrir le carnet dans Google Colab » (sous-titre 74), mais le badge est cassé en HTML et s'affiche en syntaxe Markdown brute (`![Open In Colab](https://colab.research.google.com/...)`).
- Scène 6 (`cockpit-modeles.png`, planche `scene-06.jpg` images 7-9) : la capture pleine page en portrait est réduite dans une étroite colonne centrale du cadre 16:9, ce qui rend le texte des cartes de modèles très petit et difficilement lisible sur ces plans (contrairement aux images 2-3 du clip vidéo où l'onglet Modèles est lisible).
- Scènes 2, 6, 7 et 8 (`docs/video/sous-titres.srt`, sous-titres 22, 66, 70, 71, 74, 79) : plusieurs termes techniques employés dans la narration ne sont pas expliqués simplement pour un débutant (« code de sortie zéro », « modeles point yaml », « dépôt », « fichiers suivis par git », « Google Colab », « cloner le dépôt »).

VERDICT_GEMINI ECARTS n=3
