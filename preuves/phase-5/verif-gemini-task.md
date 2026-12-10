# Mandat de vérification vidéo pour Antigravity (Gemini 4 Néon)

Rôle : vérificateur indépendant. Tu ne modifies aucun fichier, sauf ton rapport `preuves/phase-5/verif-gemini.md`.
Tu ne lances aucune commande : tu lis seulement les fichiers.

## Ce que je fournis
- Vidéo : `docs/video/process-assistant.mp4` et ses sous-titres `docs/video/sous-titres.srt`.
- Planches : `preuves/phase-5/planches/scene-NN.jpg`. Chaque planche a 12 images du chapitre, dans l'ordre de lecture gauche-droite puis haut-bas.
- Chapitres : `preuves/phase-5/planches/chapitres.json` (titres et horodatages ffprobe).
- Script source : `docs/video/script.md` (9 scènes).
- Contrôles machine : `preuves/phase-5/controles.json`.
- Chiffres officiels : `00-DIRECTION/phase-0-verdict.md` à `phase-3b-verdict.md`, `preuves/phase-3/metriques.json`, `preuves/phase-6/migration.log`.

## Ce que tu vérifies
1. Une scène par phase : 0, 1, 2, 3 (plans), 3 (mesure), 3b, 4, 6, puis une scène finale.
2. Les images sont réelles et lisibles : pages de docs, sorties de terminal, captures du cockpit.
3. On voit : un plan numéroté avec sources fichier et page, la version NKS par date, une clarification, un refus, l'onglet Modèles, la carte des fichiers.
4. Chaque chiffre dit dans la narration ou les sous-titres correspond aux fichiers de preuve.
5. Un débutant comprend : chaque terme technique est expliqué simplement.
6. Durée entre 180 et 600 s, sous-titres présents (voir `controles.json`).

## Format du rapport `preuves/phase-5/verif-gemini.md`
- Un tableau : élément, scène, présent (OUI/NON), remarque.
- La liste des écarts, un par ligne.
- Dernière ligne exacte : `VERDICT_GEMINI CONFORME` ou `VERDICT_GEMINI ECARTS n=<nombre>`.

## Tour 2
Corrections faites après le tour 1 (`preuves/phase-5/verif-gemini-tour1.md`) :
1. Le badge Colab de `README.html` est maintenant une vraie image cliquable (`outils/docs_base.py`, fonction `inline`).
2. La capture étroite `cockpit-modeles.png` est retirée de la scène 6 ; l'onglet Modèles reste visible dans le clip.
3. La narration explique : code de sortie zéro, fichier modeles.yaml, dépôt, README, Google Colab, cloner.
La vidéo, les sous-titres, `controles.json` et les planches sont refaits. Vérifie de nouveau tout le mandat.
