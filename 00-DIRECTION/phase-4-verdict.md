# Verdict phase 4 (vérificateur indépendant, 2026-12-10)

- [ ] `python3 outils/docs_pa.py --verif` : rejoué, code de sortie 1, « carte complète : FAIL ['00-DIRECTION/phase-4-report.md'] », « VERDICT FAIL ». Le rapport de phase 4 n'est pas dans la carte des fichiers (docs à régénérer après l'écriture du rapport).
- [x] `jq .verdict preuves/captures/index.json` : "PASS", 15 captures. Deux PNG vus (cmd-refus.png : commande et réponse de refus lisibles, fond sombre, texte clair).
- [x] `grep -c colab-badge` : README.md 1, README.html 1 ; README.html porte `<img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab">`.
- [x] `tail -1 preuves/phase-4/nbconvert.log` : rc=0 ; sorties d'erreur dans carnet-execute-local.ipynb : 0.
- [x] `grep -c pillow requirements.lock` : 1.
- Étape vrai Colab (hors verdict) : colab-reel.md et les captures 02 et 04 montrent un Colab réel, GPU Tesla T4, install.sh PASS, mesure avec qwen2.5:7b fidélité 0,7941 et citations 0,7353 (sous les seuils 0,90 et 0,95), rejeu des phases en cours. Cohérent avec le texte du fichier. Ces écarts de seuil sont déclarés par l'exécutant.

VERDICT : FAIL
