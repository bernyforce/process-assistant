#!/usr/bin/env bash
# Installation en une commande. Aucun sudo. Imprime PASS ou FAIL à la fin.
set -u
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR" || exit 1
ECHEC=0
etape() { echo "== $1"; }

etape "Environnement Python (.venv)"
[ -x .venv/bin/python ] || python3 -m venv .venv || ECHEC=1
if [ -f requirements.lock ]; then
  .venv/bin/pip install -q -r requirements.lock || ECHEC=1
else
  .venv/bin/pip install -q -r requirements.txt || ECHEC=1
fi

etape "Outils système (tesseract, pdftoppm, soffice)"
for outil in tesseract pdftoppm; do
  command -v "$outil" >/dev/null 2>&1 && continue
  if command -v brew >/dev/null 2>&1; then
    brew install tesseract poppler >/dev/null 2>&1 || true
  fi
  command -v "$outil" >/dev/null 2>&1 || { echo "manquant: $outil (brew install tesseract poppler)"; ECHEC=1; }
done

command -v soffice >/dev/null 2>&1 || echo "  AVERTISSEMENT : soffice absent (LibreOffice) : seul outils/gen_corpus.py en a besoin"

etape "Modèle d'embeddings (Ollama)"
if command -v ollama >/dev/null 2>&1; then
  ollama pull bge-m3 >/dev/null 2>&1 || { echo "ollama pull bge-m3 a échoué"; ECHEC=1; }
else
  echo "ollama absent"; ECHEC=1
fi

etape "Blocs de modeles.yaml"
PYTHONPATH="$DIR" .venv/bin/python - <<'PY' || ECHEC=1
import sys, urllib.request
from rag import config
ok = True
for role, b in config.modeles().items():
    url = b["base_url"].rstrip("/") + "/models"
    try:
        urllib.request.urlopen(url, timeout=10).read(1)
        print(f"  {role}: répond ({b['modele']})")
    except Exception as e:
        print(f"  AVERTISSEMENT : {role} ne répond pas ({url}) : démarrer ce serveur avant d'utiliser le RAG ({e})")
sys.exit(0)
PY

if [ "$ECHEC" -eq 0 ]; then echo "PASS"; else echo "FAIL"; exit 1; fi
