# Exécution du carnet dans le vrai Colab (2026-12-10, 10h08 à 10h18)

- Compte Colab de Bernard, onglet Chrome existant, runtime GPU Tesla T4 (15360 MiB).
- Dépôt passé PUBLIC à 10h05 par décision de Bernard ; clone sans jeton : « clonage : OK ».
- Premier essai : install.sh en ÉCHEC, conflit pillow 11.3.0 contre 13.0.0 dans requirements.lock (capture install-conflit-pillow-avant-correction.jpg). Corrigé dans 48895bb, environnement supprimé, « Tout exécuter » relancé.
- Second essai, toutes les cellules sans erreur :
  - install.sh : PASS (capture 02).
  - phase 0 : 26 texte, 8 version, 4 clarification, 8 hors corpus.
  - phase 1 : tests OK.
  - phase 2 : second update, 0 fichier traité, 14 passages.
  - phase 3 : plan Odoo au 2026-12-10, plan NKS au 2027-04-15, question de province, refus (capture 03).
  - phase 4 (mesure avec le petit modèle qwen2.5:7b, aussi juge) : fidélité 0,7941, citations exactes 0,7353, plan numéroté 0,9412, refus 1,0, clarification 1,0, mauvaise version 0 (capture 04).
  - phase 6 : rejouer.sh 1, PASS.
- Écart constaté : avec qwen2.5:7b, la fidélité et les citations sont sous les seuils (0,90 et 0,95). Exemple réel : l'étape 4 du plan NKS cite à tort HR-ONB-001. Les seuils officiels restent ceux mesurés avec gemma-4-26B sur la machine locale (phase-3-verdict.md, 1,0 partout). Le carnet le dit dans la cellule de mesure.
- Reranker absent dans Colab (port 8092) : avertissement, sans effet bloquant.
