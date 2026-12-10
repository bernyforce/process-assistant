# Mandat phase 6 : migration rejouée

## Cibles
- Un dossier neuf hors dépôt : `/Users/bf/orca/migration-process-assistant-20261210`. Preuves dans `preuves/phase-6/`.

## Critères binaires de PASS
1. `git clone` depuis GitHub dans le dossier neuf.
2. `./install.sh` finit par `PASS`.
3. `./rejouer.sh tout` : toutes les phases `obtenu PASS, attendu PASS`, code 0, fichier `preuves/rejeu-<date>.json` du clone.
