#!/usr/bin/env python3
"""Vérifie les notebooks exécutés de preuves/notebooks/ipynb : au moins un PASS, aucun FAIL ni traceback dans les sorties."""
import json, sys
from pathlib import Path
code = 0
for f in sorted(Path(__file__).resolve().parent.parent.glob("preuves/notebooks/ipynb/*.ipynb")):
    sorties = [o for c in json.load(open(f))["cells"] if c["cell_type"] == "code" for o in c.get("outputs", [])]
    texte = "".join("".join(o.get("text", "")) + "".join(o.get("data", {}).get("text/plain", "")) for o in sorties)
    err = sum(o["output_type"] == "error" for o in sorties) + texte.count("Traceback")
    ok = texte.count("PASS") >= 1 and "FAIL" not in texte and err == 0
    code |= not ok
    print(f"{f.name:28} PASS={texte.count('PASS'):2} FAIL={texte.count('FAIL')} traceback={err} -> {'PASS' if ok else 'FAIL'}")
sys.exit(code)
