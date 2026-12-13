#!/usr/bin/env python3
"""Vérifie les notebooks exécutés de preuves/notebooks/ipynb.
On lit seulement les SORTIES des cellules de code (jamais le texte des cellules) :
au moins un PASS, aucun FAIL, aucune erreur ni traceback ; pour le complet, la ligne « BILAN : PASS » est exigée."""
import json, sys
from pathlib import Path


def sorties(f):
    """Texte de toutes les sorties des cellules de code, et nombre d'erreurs."""
    outs = [o for c in json.load(open(f, encoding="utf-8"))["cells"] if c["cell_type"] == "code" for o in c.get("outputs", [])]
    texte = "".join("".join(o.get("text", "")) + "".join(o.get("data", {}).get("text/plain", "")) for o in outs)
    return texte, sum(o["output_type"] == "error" for o in outs) + texte.count("Traceback")


code = 0
for f in sorted(Path(__file__).resolve().parent.parent.glob("preuves/notebooks/ipynb/*.ipynb")):
    texte, err = sorties(f)
    ok = "PASS" in texte and "FAIL" not in texte and err == 0
    if f.name == "process-assistant.ipynb":
        ok = ok and "BILAN : PASS" in texte
    code |= not ok
    lignes_fail = [l for l in texte.splitlines() if "FAIL" in l][:5]
    print(f"{f.name:28} PASS={texte.count('PASS'):2} FAIL={texte.count('FAIL')} erreurs={err} -> {'PASS' if ok else 'FAIL'}"
          + (f"  {lignes_fail}" if lignes_fail else ""))
sys.exit(code)
