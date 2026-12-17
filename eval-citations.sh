#!/usr/bin/env bash
# Évaluation des citations sur le corpus fictif, verdict binaire. Usage : ./eval-citations.sh  (code 0 = PASS)
# Clone neuf : branche le corpus fictif et construit l'index avant de mesurer. RAG_MODELES permet d'autres serveurs de modèles.
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$DIR/data"
export RAG_DIR="$DIR" PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}"
if [ ! -f "$DIR/dossiers.yaml" ] && [ -z "${RAG_DOSSIERS:-}" ]; then
  "$DIR/rag.sh" connect "$DIR/corpus-fictif/SharePoint" >/dev/null || exit 2
fi
if [ -z "$(ls -A "$DIR/data/collections" 2>/dev/null)" ]; then
  "$DIR/rag.sh" update >/dev/null || { echo "index : update en échec" >&2; exit 2; }
fi
exec "$DIR/.venv/bin/python" "$DIR/outils/eval_citations.py" "$@"
