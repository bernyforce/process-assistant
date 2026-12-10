#!/usr/bin/env bash
# Lanceur du RAG (le nom « rag » est pris par le paquet Python rag/). Usage : ./rag.sh connect <dossier>
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}" exec "$DIR/.venv/bin/python" -m rag.cli "$@"
