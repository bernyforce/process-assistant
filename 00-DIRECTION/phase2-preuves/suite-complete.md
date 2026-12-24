# Preuve correction 1 — suite complète main contre branche

Date : 2026-12-24. Machine : vortex. Branche courante : `amelioration-airbag-phase2` (`c97007f` avant le commit de correction).

## Préparation de l'environnement (sans téléchargement)

```text
$ cd /Users/bf/orca/projets/process-assistant && uv sync --offline
rc=2
error: No `pyproject.toml` found in current directory or any parent directory
```

`uv sync --offline` échoue : le dépôt n'a ni `pyproject.toml` ni `uv.lock`. Aucun paquet n'a été installé depuis le
réseau. L'interpréteur utilisé est celui du venv existant :
`/Users/bf/orca/workspaces/process-assistant/seabiscuit/.venv/bin/python` (Python 3.11.16), le même pour les deux
checkouts. Ce venv contient les dépendances de `requirements.lock` (dont PIL, PyYAML, numpy).

Le test `test_visite.test_tester_pass` lance `rag/visite.py`, qui appelle le chemin codé en dur `.venv/bin/python`
depuis la racine du checkout. Pour que ce chemin existe dans les deux checkouts sans installer quoi que ce soit, un
lien symbolique temporaire `.venv` vers le venv existant a été créé dans le checkout de travail et dans le worktree
temporaire de `main`, puis supprimé après les essais. Ces liens ne sont jamais suivis par git (`.venv/` est ignoré).

## Suite complète sur main (worktree temporaire en lecture, supprimé)

Worktree : `git worktree add --detach /tmp/pa-main-goAe9k main` (base `b450fa5`), supprimé ensuite par
`git worktree remove --force /tmp/pa-main-goAe9k`.

Commande rejouée, même interpréteur :

```bash
PYTHONDONTWRITEBYTECODE=1 /Users/bf/orca/workspaces/process-assistant/seabiscuit/.venv/bin/python -m unittest discover -s tests
```

Sortie complète (code de sortie 0) :

```text
.............................................................................
----------------------------------------------------------------------
Ran 77 tests in 22.338s

OK
```

## Suite complète sur amelioration-airbag-phase2

Commande rejouée, même interpréteur :

```bash
PYTHONDONTWRITEBYTECODE=1 /Users/bf/orca/workspaces/process-assistant/seabiscuit/.venv/bin/python -m unittest discover -s tests
```

Sortie complète (code de sortie 0) :

```text
...................................................................................
----------------------------------------------------------------------
Ran 83 tests in 28.903s

OK
```

Écart de nombre : 83 - 77 = 6 tests, exactement les 6 tests nouveaux de `tests/test_n8n_bridge.py` ajoutés par
l'action 2. Les deux suites finissent avec zéro erreur et zéro échec avec le même interpréteur.

## Correction du carnet Colab

- Texte d'intro de `notebooks/colab-rag-drive.ipynb` corrigé : il dit maintenant qu'il s'ouvre depuis Google Drive
  avec le compte propriétaire et qu'il clone le code public de GitHub `main`, sans les ajouts de la branche
  `amelioration-airbag-phase2` (pont n8n, DVC, ce carnet).
- Ancien fichier Drive : id `1ndm6J5WW6FTRsrLya2WcpnVRR-4Nuxyi`, 7 082 octets (intro ancienne). Mis à jour par
  dépôt d'une nouvelle version puis archivé : déplacé avec `orca drive move` dans le dossier
  `archive-process-assistant` (id `1gbbFPkhOsmiShRznODCuGTZZkAFGf-wr`). Aucune suppression.
- Nouveau fichier Drive : id `1hcrzzOfrBNFjBuDFLHdXYwuAME-L5u_o`, 7 170 octets, déposé avec
  `orca drive upload notebooks/colab-rag-drive.ipynb --json`, nom `colab-rag-drive.ipynb`.
  Aucun partage demandé (`orca drive share` non appelé). Accès anonyme vérifié : `/view` → HTTP 401 ;
  `uc?id=...&export=download` → redirection vers `accounts.google.com` (connexion requise), aucun contenu renvoyé.
- Lien remplacé par `https://colab.research.google.com/drive/1hcrzzOfrBNFjBuDFLHdXYwuAME-L5u_o` dans
  `notebooks/colab-rag-drive.ipynb`, `README.md`, `README.html` et `docs/index.md` (puis `docs/` régénéré).
  L'ancien id `1ndm6J5WW6FTRsrLya2WcpnVRR-4Nuxyi` reste seulement dans les preuves historiques
  `action-4-colab.md` et dans la preuve ci-dessous.
- Note : la copie Drive déposée contient le texte corrigé ; son badge Markdown interne, figé avant la
  connaissance du nouvel id, pointe encore l'ancien id archivé. Le carnet du dépôt et le README pointent le
  nouvel id.

Sauvegardes avant modification (safe-backup.py, SHA-256 vérifié) : `notebooks/colab-rag-drive.ipynb`,
`README.md`, `README.html`, `docs/index.md`, `docs/index.html`, et les 73 fichiers `docs/**/*.md|html` avant
régénération.

## Contrôles finaux

- `python3 outils/verifier_docs.py` → `VERDICT PASS (50 fichiers de code, 0 erreurs)`.
- `python3 outils/docs_pa.py --verif` → `carte complète : PASS`, `liens internes : PASS`,
  `HTML 5 thèmes + retour en haut : PASS 36 pages`, `VERDICT PASS`.
- Liens internes md/html suivis : 204 contrôlés, 0 cassé.
- `gitleaks detect --no-git --source . --redact --no-banner --config outils/gitleaks.toml` → `no leaks found`
  (code 0).
- Suite complète : main 77 tests OK, branche 83 tests OK, même interpréteur ; worktree main supprimé.
