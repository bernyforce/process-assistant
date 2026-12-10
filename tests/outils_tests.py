"""Aides communes : environnement isolé (RAG_DATA, RAG_MODELES, RAG_DOSSIERS, RAG_CONFIG) et appel du CLI."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent


def bloc(url, modele):
    return {"fournisseur": "local", "base_url": url, "modele": modele, "cle_env": ""}


def ecrire_modeles(chemin, rep, emb, vis, actif_vision=True):
    d = {"reponse": rep, "embeddings": emb, "vision": dict(vis, actif=actif_vision)}
    Path(chemin).write_text(yaml.safe_dump(d), encoding="utf-8")


class Env:
    """Un RAG isolé dans un dossier temporaire."""

    def __init__(self, url, rep="rep-a", emb="emb-a", vis="vis-a"):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.vars = {"RAG_DATA": str(t / "data"), "RAG_MODELES": str(t / "modeles.yaml"),
                     "RAG_DOSSIERS": str(t / "dossiers.yaml"), "RAG_CONFIG": str(t / "config.yaml")}
        reg = yaml.safe_load((RACINE / "config.yaml").read_text(encoding="utf-8"))
        reg["seuil_refus"] = -1.0  # les faux vecteurs ne portent aucun sens
        Path(self.vars["RAG_CONFIG"]).write_text(yaml.safe_dump(reg), encoding="utf-8")
        Path(self.vars["RAG_DOSSIERS"]).write_text("dossiers: []\n", encoding="utf-8")
        self.modeles(url, rep, emb, vis)

    def modeles(self, url, rep="rep-a", emb="emb-a", vis="vis-a"):
        ecrire_modeles(self.vars["RAG_MODELES"], bloc(url, rep), bloc(url, emb), bloc(url, vis))

    def appliquer(self):
        """Pour les appels en processus : place les variables dans os.environ."""
        os.environ.update(self.vars)

    def cli(self, *args):
        env = dict(os.environ, **self.vars, PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, "-m", "rag.cli", *args], cwd=str(RACINE), env=env,
                           capture_output=True, text=True, timeout=300)
        return r.returncode, r.stdout, r.stderr

    def update(self, *args):
        code, out, err = self.cli("update", *args)
        lignes = [json.loads(l) for l in out.splitlines() if l.startswith("{")]
        return code, lignes, err

    def fermer(self):
        self.tmp.cleanup()
