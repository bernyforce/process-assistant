# Mandat phase 4 : explicabilité

## Cibles
- `outils/captures.py`, `preuves/captures/`, `outils/docs_pa.py`, `docs/`, `README.md`, `README.html`, `notebooks/`, `preuves/phase-4/`, `preuves/colab/`.

## Interdits
- Écrire dans le corpus, modifier un verdict ou le jeu d'or.

## Critères binaires de PASS
1. `python3 outils/captures.py` : `preuves/captures/index.json` dit PASS, 15 captures, luminance > 10.
2. `python3 outils/docs_pa.py --verif` : `VERDICT PASS`.
3. `README.md` contient le badge Colab vers `notebooks/process-assistant.ipynb` et les étapes d'installation.
4. Carnet exécuté en local avec nbconvert : `preuves/phase-4/nbconvert.log` finit par `rc=0`.
5. Étape restée ouverte : exécution dans le vrai Colab (preuves dans `preuves/colab/`).
