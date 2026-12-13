# Phase 4 : Explicabilité

**But.** Carte des fichiers, code déterminant par phase, captures, carnet Colab, README avec badge.

## Commandes

- `python3 outils/captures.py` : PASS.
- `python3 outils/docs_pa.py --verif` : PASS.
- Carnet : notebooks/process-assistant.ipynb (badge dans le README).

## Code déterminant

### `outils/docs_pa.py:105-112` (fonction)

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


## Fichiers ajoutés

- `outils/docs_pa.py` : génère docs/ et contrôle carte, extraits et liens.
- `outils/docs_base.py` : Markdown vers HTML, liste déroulante des 5 thèmes (commit 0804c3e).
- `outils/captures.py` : captures réelles.
- `outils/gen-init-docs.py` : documents d'initialisation MD et HTML.
- `outils/verifier_docs.py` : échoue si une fiche est plus ancienne que le code qu'elle cite, ou si un code n'est cité nulle part.
- `notebooks/fabriquer_carnet.py` : génère les carnets par phase (commit f34bbd6).
- `notebooks/process-assistant.ipynb` : carnet complet.
- `outils/executer_notebooks.sh` : exécute les carnets avec le .venv.
- `outils/verifier_notebooks.py` : lit les sorties des carnets et exige BILAN : PASS (commit 67301d7).
- `notebooks/phase-4.ipynb` : carnet qui rejoue la phase 4.

## Chaîne d'appel

`outils/docs_pa.py` appelle `docs_base.ecrire` pour chaque page. `notebooks/fabriquer_carnet.py` écrit les `.ipynb`, `outils/executer_notebooks.sh` les exécute, `outils/verifier_notebooks.py` lit les sorties.

## Preuve

`python3 outils/docs_pa.py --verif`, `python3 outils/verifier_docs.py`, `preuves/notebooks/`.

## Changements

- 2026-12-13 : commit `85d7a5f`, Cockpit : fiches des modèles (rôle, flux, service, emplacement sur disque), pages /plan et /apprendre, contrôle des liens
- 2026-12-13 : commit `67301d7`, Carte des fichiers à jour ; verifier_notebooks lit les sorties seules et exige BILAN : PASS
- 2026-12-13 : commit `f34bbd6`, Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- 2026-12-13 : commit `0804c3e`, Thèmes : liste déroulante unique à la place des 5 boutons
- 2026-12-10 : commit `59e9236`, Phases 4 à 6 : vidéo vérifiée, migration rejouée, Colab réel, rapports
- 2026-12-10 : commit `48895bb`, Phase 4 : captures, docs, README avec badge, correction du doublon pillow dans requirements.lock
- 2026-12-10 : commit `f9454c6`, Process Assistant : code RAG, module plan, corpus fictif, jeu d'or, outils, carnet Colab
- 2026-12-10 : commit `49c2c9c`, Documents d'initialisation : cadre, cahier des charges, jalons, conformité
- 2026-12-13 : fiche complétée (fichiers, chaîne d'appel, preuve, changements), mandat `documentation-phases-task.md`.

Mandat, rapport et verdict : `00-DIRECTION/phase-4-task.md`, `phase-4-report.md`, `phase-4-verdict.md`.

[Retour à l'index](../index.md)
