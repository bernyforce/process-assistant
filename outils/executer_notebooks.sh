#!/usr/bin/env bash
# Exécute les notebooks avec le .venv du dépôt. Usage : outils/executer_notebooks.sh [phase-0 phase-1 ... process-assistant]
# Sorties : preuves/notebooks/ipynb/<nom>.ipynb ; journaux : preuves/notebooks/log/<nom>.log ; durées : preuves/notebooks/log/durees.tsv
set -u
cd "$(dirname "$0")/.."
NOMS=("$@"); [ ${#NOMS[@]} -eq 0 ] && NOMS=(phase-0 phase-1 phase-2 phase-3 phase-3b phase-4 phase-5 phase-6 process-assistant)
mkdir -p preuves/notebooks/ipynb preuves/notebooks/log
for n in "${NOMS[@]}"; do
  t0=$(date +%s)
  PYDEVD_DISABLE_FILE_VALIDATION=1 .venv/bin/jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=1800 \
    --ExecutePreprocessor.kernel_name=python3 --output-dir preuves/notebooks/ipynb "notebooks/$n.ipynb" >"preuves/notebooks/log/$n.log" 2>&1
  c=$?; d=$(( $(date +%s) - t0 ))
  printf "%s\t%s\t%ss\n" "$n" "$c" "$d" | tee -a preuves/notebooks/log/durees.tsv
done
