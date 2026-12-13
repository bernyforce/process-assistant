# Phase 6 : Migration rejouée

**But.** Cloner le dépôt dans un dossier neuf, installer et rejouer comme sur une autre machine.

## Commandes

- `git clone` dans un dossier neuf hors du dépôt
- `./install.sh` puis `./rejouer.sh tout`.

## Code déterminant

### `outils/rejouer.py:75-83` (p6)

Export de l'index et scan gitleaks : ce qui part sur l'autre machine ne contient aucun secret.

```python
def p6():
    """Phase 6 en léger : exporter l'index dans une archive, puis vérifier avec gitleaks qu'aucun secret ne part."""
    tmp = Path(tempfile.mkdtemp(prefix="rejeu-mig-")).resolve()
    arch = tmp / "rag.tar.gz"
    c, o = run(["./rag.sh", "export", str(arch)])
    crit("6", "export code 0", o.strip()[-120:], c == 0 and arch.exists())
    c, o = run(["gitleaks", "detect", "--source", ".", "--redact", "--no-banner", "--config", "outils/gitleaks.toml"])
    crit("6", "gitleaks 0 fuite", o.strip()[-100:], c == 0)
    shutil.rmtree(tmp, ignore_errors=True)
```

## Captures réelles

- [cmd-rejouer](../../preuves/captures/cmd-rejouer.png)

## Fichiers ajoutés

- `outils/rejouer.py` : contrôles rejouables par phase.
- `notebooks/phase-6.ipynb` : carnet qui rejoue la phase 6.

## Chaîne d'appel

`./rejouer.sh tout` appelle `outils/rejouer.py`, qui lance chaque phase puis `p6` (export et gitleaks).

## Preuve

`preuves/phase-6/`, `preuves/rejeu-*.json`.

## Changements

- 2026-12-13 : commit `f34bbd6`, Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- 2026-12-10 : commit `f9454c6`, Process Assistant : code RAG, module plan, corpus fictif, jeu d'or, outils, carnet Colab
- 2026-12-13 : fiche complétée (fichiers, chaîne d'appel, preuve, changements), mandat `documentation-phases-task.md`.

Mandat, rapport et verdict : `00-DIRECTION/phase-6-task.md`, `phase-6-report.md`, `phase-6-verdict.md`.

[Retour à l'index](../index.md)
