#!/usr/bin/env bash
# Reconstruit toute la vidéo depuis docs/video/script.md : narration (Voicebox, voix Bf_voice), images réelles, sous-titres, montage, contrôles.
# Usage : docs/video/fabriquer.sh [audio|images|assembler|controles|tout]   (défaut : tout)
# Prérequis : ffmpeg, rsync, Voicebox lancé (le script le demande à macOS), python3 avec playwright (chromium installé), .venv du dépôt.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"
PY="${PYTHON_VIDEO:-python3}"
export PYTHONDONTWRITEBYTECODE=1
etape="${1:-tout}"
mkdir -p "$DIR/sortie" "$ROOT/preuves/phase-5"

demarrer_voicebox() {
  if ! curl -s --max-time 3 http://127.0.0.1:17493/health | grep -q '"healthy"'; then
    open -g -a Voicebox || true
    for _ in $(seq 1 60); do
      curl -s --max-time 3 http://127.0.0.1:17493/health | grep -q '"healthy"' && return 0
      sleep 2
    done
    echo "Voicebox ne répond pas" >&2; exit 2
  fi
}

# Les verdicts cités dans le script sont lus dans les fichiers de verdict.
verifier_verdicts() {
  grep -q 'PASS' "$ROOT/00-DIRECTION/phase-3-verdict.md" || { echo "phase 3 : verdict PASS absent" >&2; exit 3; }
}

lancer() {
  case "$1" in
    audio)      demarrer_voicebox; "$PY" "$DIR/montage.py" audio ;;
    images)     "$PY" "$DIR/montage.py" images ;;
    assembler)  "$PY" "$DIR/montage.py" assembler ;;
    controles)  verifier_verdicts; "$PY" "$DIR/montage.py" controles ;;
    *) echo "usage : $0 [audio|images|assembler|controles|tout]" >&2; exit 1 ;;
  esac
}

if [ "$etape" = "tout" ]; then
  for e in audio images assembler controles; do lancer "$e"; done
else
  lancer "$etape"
fi
