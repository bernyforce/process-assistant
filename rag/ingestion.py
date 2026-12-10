"""Module ingestion : parcourt un dossier et rend des enregistrements « fichier »."""
import hashlib
import os
from pathlib import Path

from .contrats import valider


def empreinte(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def parcourir(collection, dossier, reglages, avec_empreinte=True):
    """Rend tous les fichiers du dossier avec un statut : pris_en_charge, exclu_<raison>, illisible_<raison>."""
    dossier = Path(dossier)
    exts = set(reglages["extensions"])
    exclus = set(reglages["dossiers_exclus"])
    tmax = reglages["taille_max_mo"] * 1024 * 1024
    for racine, sous, fichiers in os.walk(dossier):
        sous.sort()
        for s in [s for s in sous if s in exclus]:  # code tiers : compté, jamais ouvert
            for r2, _, f2 in os.walk(Path(racine) / s):
                for f in f2:
                    yield _rec(collection, dossier, Path(r2) / f, "exclu_dossier_code", None)
        sous[:] = [s for s in sous if s not in exclus]
        for f in sorted(fichiers):
            p = Path(racine) / f
            ext = p.suffix.lower()
            if f.startswith(".") or f.startswith("~$"):
                yield _rec(collection, dossier, p, "exclu_cache", None)
            elif ext not in exts:
                yield _rec(collection, dossier, p, "exclu_extension", None)
            else:
                try:
                    taille = p.stat().st_size
                    if taille == 0:
                        yield _rec(collection, dossier, p, "illisible_vide", None)
                    elif taille > tmax:
                        yield _rec(collection, dossier, p, "exclu_taille", None)
                    else:
                        sha = empreinte(p) if avec_empreinte else ""
                        yield _rec(collection, dossier, p, "pris_en_charge", sha)
                except OSError as e:
                    yield _rec(collection, dossier, p, f"illisible_{type(e).__name__}", None)


def _rec(collection, dossier, p, statut, sha):
    try:
        taille = p.stat().st_size
    except OSError:
        taille = -1
    return valider("fichier", {"collection": collection, "chemin": str(p), "relatif": str(p.relative_to(dossier)),
                               "sha256": sha or "", "taille": taille, "statut": statut})
