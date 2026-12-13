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

Mandat, rapport et verdict : `00-DIRECTION/phase-2-task.md`, `phase-2-report.md`, `phase-2-verdict.md`.

[Retour à l'index](../index.md)
