"""Validation des contrats JSON entre modules (contrats/contrats.json)."""
import json
from pathlib import Path

_SCHEMAS = json.loads((Path(__file__).resolve().parent.parent / "contrats" / "contrats.json").read_text(encoding="utf-8"))
_TYPES = {"str": str, "int": int, "float": (float, int), "bool": bool, "list": list}


def valider(nom, obj):
    """Lève ValueError si obj ne respecte pas le contrat nommé. Rend obj sinon."""
    if nom not in _SCHEMAS:
        raise ValueError(f"contrat inconnu: {nom}")
    if not isinstance(obj, dict):
        raise ValueError(f"contrat {nom}: un dictionnaire est attendu")
    for champ, t in _SCHEMAS[nom]["requis"].items():
        if champ not in obj:
            raise ValueError(f"contrat {nom}: champ manquant {champ}")
        v = obj[champ]
        if t in ("int", "float") and isinstance(v, bool) or not isinstance(v, _TYPES[t]):
            raise ValueError(f"contrat {nom}: {champ} doit être {t}")
    return obj
