#!/usr/bin/env bash
# Rejeu des preuves légères. Usage : ./rejouer.sh [N|tout] [--complet]  (--complet : ajoute l'évaluation, longue)
# Sans dossiers.yaml (clone propre, pas de corpus) : les phases 2 et 6 sont marquées NON_REJOUABLE_SANS_CORPUS.
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$DIR/data"
export RAG_DIR="$DIR"
# Clone neuf : le corpus fictif versionné est branché automatiquement (pour les vrais documents : ./rag.sh connect <dossier>).
if [ ! -f "$DIR/dossiers.yaml" ] && [ -z "${RAG_DOSSIERS:-}" ] && [ -d "$DIR/corpus-fictif/SharePoint" ]; then
  "$DIR/rag.sh" connect "$DIR/corpus-fictif/SharePoint" >/dev/null
fi
export PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}"
# Phase 2 sur clone neuf : si l'index est absent, un update d'amorçage précède la mesure (traites=0 au second update).
CIBLE="$(printf '%s\n' "$@" | grep -v '^--' | head -n 1)"
if { [ -z "$CIBLE" ] || [ "$CIBLE" = "tout" ] || [ "$CIBLE" = "2" ]; } && { [ -f "$DIR/dossiers.yaml" ] || [ -n "${RAG_DOSSIERS:-}" ]; } \
   && [ -z "$(ls -A "$DIR/data/collections" 2>/dev/null)" ]; then
  echo "index absent : update d'amorçage" >&2
  "$DIR/rag.sh" update >/dev/null || echo "amorçage en échec" >&2
fi
if [ -f "$DIR/dossiers.yaml" ] || [ -n "${RAG_DOSSIERS:-}" ]; then
  exec "$DIR/.venv/bin/python" "$DIR/outils/rejouer.py" "$@"
fi
echo "dossiers.yaml absent : phases 2 et 6 NON_REJOUABLE_SANS_CORPUS" >&2
exec "$DIR/.venv/bin/python" - "$@" <<'PY'
import sys, os, json, datetime
sys.path.insert(0, os.environ["RAG_DIR"] + "/outils")
import rejouer as r
SANS = ("2", "6")
for p in SANS:
    r.PHASES[p] = lambda: None
code = r.main()
f = r.R / "preuves" / f"rejeu-{datetime.date.today()}.json"
d = json.loads(f.read_text(encoding="utf-8"))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
cible = args[0] if args else "tout"
for p in SANS:
    if cible in ("tout", p):
        d["phases"][p] = {"obtenu": "NON_REJOUABLE_SANS_CORPUS", "attendu": r.ATTENDU[p], "conforme": False}
d["tout_pass"] = False
f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("phases", ", ".join(SANS), ": NON_REJOUABLE_SANS_CORPUS")
sys.exit(1)
PY
