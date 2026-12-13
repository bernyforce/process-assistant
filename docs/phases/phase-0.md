# Phase 0 : Corpus fictif et jeu d'or

**But.** Fabriquer un corpus SharePoint inventé (PDF, PDF scanné, Word, image JPG ; anglais et français) et un jeu d'or de 46 questions.

## Commandes

- `.venv/bin/python outils/gen_corpus.py` : PASS 9 fichiers.
- `./rejouer.sh 0`.

## Code déterminant

### `outils/gen_corpus.py:137-159` (main)

Chaque format est produit à part : Word direct, PDF par LibreOffice, scan par image bruitée. Le scan force l'OCR.

```python
def main():
    """Fabrique les 9 documents fictifs dans le dossier demandé (efface d'abord ce dossier).
    Word direct, PDF via LibreOffice, scan = image bruitée pour forcer l'OCR."""
    sortie = Path(sys.argv[1] if len(sys.argv) > 1 else RACINE / "corpus-fictif" / "SharePoint")
    if sortie.exists():
        shutil.rmtree(sortie)
    for k, (dossier, nom, fmt, titre, entete, pages) in enumerate(DOCS):
        d = sortie / dossier
        d.mkdir(parents=True, exist_ok=True)
        if fmt == "docx":
            _docx(titre, entete, pages, d / f"{nom}.docx")
        elif fmt == "pdf":
            with tempfile.TemporaryDirectory() as t:
                _docx(titre, entete, pages, Path(t) / f"{nom}.docx")
                subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(d), str(Path(t) / f"{nom}.docx")],
                               check=True, capture_output=True)
        elif fmt == "jpg":
            _scan(titre, entete, pages[0], k).convert("RGB").save(d / f"{nom}.jpg", quality=85)
        elif fmt == "pdf-scan":
            _scan(titre, entete, pages[0], k).convert("RGB").save(d / f"{nom}.pdf", resolution=200)
    n = sum(1 for f in sortie.rglob("*") if f.is_file())
    print(f"PASS {n} fichiers dans {sortie}")
    return 0
```

## Captures réelles

- [structure-fichiers](../../preuves/captures/structure-fichiers.png)

## Fichiers ajoutés

- `outils/gen_corpus.py` : fabrique le corpus SharePoint fictif.
- `notebooks/phase-0.ipynb` : carnet qui rejoue la phase 0.

## Chaîne d'appel

`.venv/bin/python outils/gen_corpus.py` appelle `main` de `outils/gen_corpus.py`, qui écrit les fichiers de `corpus-fictif/SharePoint`.

## Preuve

`preuves/phase-0/` (dont `jeu-or.csv`) ; contrôle rejouable : `./rejouer.sh 0`.

## Changements

- 2026-12-13 : commit `f34bbd6`, Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- 2026-12-10 : commit `f9454c6`, Process Assistant : code RAG, module plan, corpus fictif, jeu d'or, outils, carnet Colab
- 2026-12-13 : fiche complétée (fichiers, chaîne d'appel, preuve, changements), mandat `documentation-phases-task.md`.

Mandat, rapport et verdict : `00-DIRECTION/phase-0-task.md`, `phase-0-report.md`, `phase-0-verdict.md`.

[Retour à l'index](../index.md)
