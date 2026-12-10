# Rapport phase 4 (exécutant)

- Captures réelles : `python3 outils/captures.py` a produit 15 captures (12 commandes rejouées, 3 vues du cockpit). Premier contrôle en FAIL : luminance non calculée (PIL absent du python3 système) et code `None` pour les vues du cockpit. Correction dans `outils/captures.py` (repli sur le python de `.venv`), puis recalcul : `preuves/captures/index.json` PASS, luminances de 16,3 à 247,5.
- Documentation : `python3 outils/docs_pa.py` puis `--verif` : VERDICT PASS (carte complète, liens internes, 29 pages HTML en 5 thèmes avec retour en haut).
- README : badge Colab, installation en 5 étapes, usage, passage aux vrais documents. `README.html` régénéré ; le badge en HTML est réparé dans `outils/docs_base.py` (écart relevé par Gemini au tour 1).
- Carnet en local (nbconvert, CPU, gemma-4-26B) : premier essai en ÉCHEC, car `requirements.lock` fixait pillow deux fois (11.3.0 et 13.0.0). Doublon 13.0.0 retiré. Second essai : `preuves/phase-4/nbconvert.log` finit par `rc=0`, toutes les cellules sans erreur, mesure à 1,0 partout (`preuves/phase-4/carnet-execute-local.ipynb`).
- Vrai Colab (T4) : exécuté après passage du dépôt en public, toutes les cellules sans erreur ; mesure avec qwen2.5:7b sous les seuils (fidélité 0,79, citations 0,74). Détail et captures : `preuves/colab/colab-reel.md`.
- Texte du carnet mis à jour : dépôt public, jeton facultatif (`notebooks/fabriquer_carnet.py`).
