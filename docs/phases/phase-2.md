# Phase 2 : Brancher le dossier SharePoint

**But.** Brancher un dossier avec `rag.sh connect`, l'indexer, et vérifier que toutes les pages sont lues.

## Commandes

- `./rag.sh connect corpus-fictif/SharePoint`
- `./rag.sh update` deux fois : traites = 0 au second.
- `./rejouer.sh 2`.

## Code déterminant

### `rag/cli.py:21-34` (cmd_connect)

Brancher un dossier = l'écrire dans dossiers.yaml. Pour les vrais documents, seul ce chemin change.

```python
def cmd_connect(a):
    """Branche un dossier : l'ajoute à dossiers.yaml avec un nom de collection stable.
    Rien n'est lu ici ; la lecture et l'indexation se font avec `update`."""
    chemin = Path(a.dossier).expanduser().resolve()
    if not chemin.is_dir():
        print(f"Dossier introuvable: {chemin}", file=sys.stderr)
        return 1
    liste = config.dossiers()
    nom = config.nom_collection(chemin)
    if not any(d["chemin"] == str(chemin) for d in liste):
        liste.append({"chemin": str(chemin), "collection": nom})
        config.ecrire_dossiers(liste)
    _sortie({"connecte": str(chemin), "collection": nom})
    return 0
```

## Captures réelles

- [cmd-connect](../../preuves/captures/cmd-connect.png)
- [cmd-update](../../preuves/captures/cmd-update.png)

## Fichiers ajoutés

- `rag/cli.py` : commandes connect, update, status, ask, search, serve, export, import.
- `rag/config.py` : lecture des YAML et des variables RAG_*.
- `rag/ingestion.py` : parcours du dossier branché.
- `rag/extraction.py` : lecture PDF, Word, images en unités fichier et page.
- `rag/vision.py` : OCR tesseract, puis modèle de vision si actif.
- `rag/decoupage.py` : découpage en passages.
- `rag/index.py` : index SQLite (vecteurs et FTS5).
- `notebooks/phase-2.ipynb` : carnet qui rejoue la phase 2.

## Chaîne d'appel

`./rag.sh connect` appelle `cmd_connect` (écrit `dossiers.yaml`). `./rag.sh update` appelle `cmd_update`, puis `ingestion`, `extraction` (avec `vision`), `decoupage`, `client` pour les embeddings et `index`.

## Preuve

Second `./rag.sh update` avec traites = 0 ; contrôle rejouable : `./rejouer.sh 2`.

## Changements

- 2026-12-13 : commit `f34bbd6`, Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- 2026-12-10 : commit `f9454c6`, Process Assistant : code RAG, module plan, corpus fictif, jeu d'or, outils, carnet Colab
- 2026-12-13 : fiche complétée (fichiers, chaîne d'appel, preuve, changements), mandat `documentation-phases-task.md`.

Mandat, rapport et verdict : `00-DIRECTION/phase-2-task.md`, `phase-2-report.md`, `phase-2-verdict.md`.

[Retour à l'index](../index.md)
