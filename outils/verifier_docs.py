#!/usr/bin/env python3
"""Vérifie que la documentation de docs/ suit le code.
Échoue (code 1) si un fichier de code de rag/, outils/ ou notebooks/ n'est cité par aucune fiche,
ou s'il a un commit plus récent que l'une des fiches qui le citent.
Fiches : docs/phases/*.md et docs/index.md. Une fiche modifiée et non commitée compte comme datée de maintenant.
Usage : python3 outils/verifier_docs.py"""
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parent.parent
MAINTENANT = time.time()
DOSSIERS = ("rag/", "outils/", "notebooks/")
EXTENSIONS = (".py", ".sh", ".ipynb", ".plist")


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=R, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        print("git en échec :", e, file=sys.stderr)
        return ""


def date_commit(chemin):
    """Horodatage du dernier commit du fichier ; maintenant s'il a des changements non commités."""
    if git("status", "--porcelain", "--", chemin).strip():
        return MAINTENANT
    t = git("log", "-1", "--format=%ct", "--", chemin).strip()
    return int(t) if t else MAINTENANT


def codes():
    return sorted(f for f in git("ls-files", *DOSSIERS).splitlines() if f.endswith(EXTENSIONS))


def fiches():
    return sorted(str(p.relative_to(R)) for p in (R / "docs/phases").glob("*.md")) + ["docs/index.md"]


def verifier():
    textes = {f: (R / f).read_text(encoding="utf-8") for f in fiches() if (R / f).exists()}
    dates = {f: date_commit(f) for f in textes}
    erreurs = []
    for c in codes():
        citants = [f for f, t in textes.items() if f"`{c}`" in t]
        if not citants:
            erreurs.append(f"non cité : {c}")
            continue
        dc = date_commit(c)
        erreurs += [f"fiche plus ancienne que le code : {f} < {c}" for f in citants if dates[f] < dc]
    return erreurs


def main():
    erreurs = verifier()
    for e in erreurs:
        print("FAIL", e)
    print("VERDICT", "PASS" if not erreurs else "FAIL", f"({len(codes())} fichiers de code, {len(erreurs)} erreurs)")
    return 0 if not erreurs else 1


if __name__ == "__main__":
    sys.exit(main())
