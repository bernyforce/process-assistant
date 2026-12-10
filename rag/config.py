"""Lecture de config.yaml, modeles.yaml, dossiers.yaml. Les variables d'environnement sont relues à chaque appel."""
import datetime
import hashlib
import json
import os
import re
from pathlib import Path

import yaml

_ICI = Path(__file__).resolve().parent.parent


def racine():
    return Path(os.environ.get("RAG_RACINE", _ICI))


def data():
    return Path(os.environ.get("RAG_DATA", racine() / "data"))


def fichier_config():
    return Path(os.environ.get("RAG_CONFIG", racine() / "config.yaml"))


def fichier_modeles():
    return Path(os.environ.get("RAG_MODELES", racine() / "modeles.yaml"))


def fichier_dossiers():
    return Path(os.environ.get("RAG_DOSSIERS", racine() / "dossiers.yaml"))


def reglages():
    return yaml.safe_load(fichier_config().read_text(encoding="utf-8"))


def modeles():
    return yaml.safe_load(fichier_modeles().read_text(encoding="utf-8"))


def dossiers():
    f = fichier_dossiers()
    d = (yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else None) or {}
    return d.get("dossiers") or []


def ecrire_dossiers(liste):
    entete = "# Dossiers branchés au RAG. Modifiez avec : rag connect <dossier> / rag disconnect <dossier>\n"
    fichier_dossiers().write_text(entete + yaml.safe_dump({"dossiers": liste}, allow_unicode=True, sort_keys=False), encoding="utf-8")


def nom_collection(chemin):
    """Nom stable d'une collection : nom du dossier nettoyé + 8 caractères d'empreinte du chemin absolu."""
    p = str(Path(chemin).expanduser().resolve())
    base = re.sub(r"[^A-Za-z0-9_-]+", "_", Path(p).name).strip("_")[:40] or "dossier"
    return f"{base}-{hashlib.sha256(p.encode()).hexdigest()[:8]}"


def dossier_collection(collection):
    return data() / "collections" / collection


def journaliser(fichier, erreur):
    """Ajoute une ligne à data/journal.jsonl. Ne lève jamais."""
    try:
        data().mkdir(parents=True, exist_ok=True)
        ligne = {"horodatage": datetime.datetime.now().isoformat(timespec="seconds"), "fichier": str(fichier), "erreur": str(erreur)[:500]}
        with open(data() / "journal.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    except Exception:
        pass
