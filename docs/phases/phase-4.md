# Phase 4 : Explicabilité

**But.** Carte des fichiers, code déterminant par phase, captures, carnet Colab, README avec badge.

## Commandes

- `python3 outils/captures.py` : PASS.
- `python3 outils/docs_pa.py --verif` : PASS.
- Carnet : notebooks/process-assistant.ipynb (badge dans le README).

## Code déterminant

### `outils/docs_pa.py:89-96` (fonction)

Les extraits de cette documentation sont lus dans le code au moment de la génération : ils ne peuvent pas dériver.

```python
def fonction(chemin, nom):
    """(ligne début, ligne fin, texte) de la fonction `nom` dans chemin."""
    src = (R / chemin).read_text(encoding="utf-8")
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == nom:
            lignes = src.splitlines()[n.lineno - 1:n.end_lineno]
            return n.lineno, n.end_lineno, "\n".join(lignes)
    raise KeyError(f"{chemin}:{nom}")
```


Mandat, rapport et verdict : `00-DIRECTION/phase-4-task.md`, `phase-4-report.md`, `phase-4-verdict.md`.

[Retour à l'index](../index.md)
