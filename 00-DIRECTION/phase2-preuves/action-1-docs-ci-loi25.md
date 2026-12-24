# Preuve action 1 — docs, liens, CI, SHA-256, .env, Loi 25

Branche : `amelioration-airbag-phase2` (depuis `main` `b450fa5`). Commit du plan phase 1 : `2f926ee`.

## Vérification préalable obligatoire de l'historique `.env`

```bash
git log --all --format=%h -- .env '.env*' | head -n 5
```

Résultat : vide (aucun `.env` suivi dans l'historique). L'action 1 peut procéder.

## Avant modification

```text
$ python3 outils/verifier_docs.py
VERDICT PASS (48 fichiers de code, 0 erreurs)

$ python3 outils/docs_pa.py --verif
carte complète : FAIL ['00-DIRECTION/PLAN-AMELIORATION.md', 'CLAUDE.md']
liens internes : PASS
HTML 5 thèmes + retour en haut : PASS 35 pages
VERDICT FAIL

$ git check-ignore .env ; echo rc=$?
rc=1

$ liens internes (md/html suivis)
liens internes controles=198 casses=1
   README.html -> REJOUER.html

$ tests cibles avant
Ran 32 tests in 11.606s — OK
```

## Changements

- `.gitignore` : ajout de `.env*`.
- `.forgejo/workflows/ci.yml` : suppression des `paths-ignore` (les commits de docs déclenchent la CI), conservation de `concurrency` et `timeout-minutes: 20`, vérification SHA-256 des téléchargements uv 0.12.18 et gitleaks 8.30.1 (empreintes lues dans les fichiers de release officiels).
- `AGENTS.md` : renvoi de plan corrigé vers `00-DIRECTION/phase-0-task.md` et `00-DIRECTION/PLAN-AMELIORATION.md`.
- `README.md` / `README.html` : lien vers la note Loi 25.
- `DONNEES.md` / `DONNEES.html` : note Loi 25 courte (corpus fictif, données hors git, modèles locaux, pas de vrai document dans Drive/Colab/DVC/dépôt public, règles avant pilote réel).
- `REJOUER.html` : version HTML 5 thèmes de `REJOUER.md`, pour que le lien `README.html -> REJOUER.html` existe.
- `docs/index.md` : entrée « Données et Loi 25 » dans les outils transverses, puis régénération `docs/` par `outils/docs_pa.py` (carte à jour avec `CLAUDE.md`, le plan, les preuves, `DONNEES` et `REJOUER.html`).

Empreintes SHA-256 vérifiées :

```text
89eadd7c76fc063887959510d5ba0ab1264dfd5f1143b925ddb73021a40acf16  uv-x86_64-unknown-linux-gnu.tar.gz
551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb  gitleaks_8.30.1_linux_x64.tar.gz
```

Sauvegardes avant modification (safe-backup.py, SHA-256 vérifié, manifestes `.origin.json` dans `.backups/`) :
- 6 fichiers manuels : `.gitignore`, `.forgejo/workflows/ci.yml`, `README.md`, `README.html`, `AGENTS.md`, `docs/index.md`
- 71 fichiers `docs/**/*.md|html` sauvegardés avant régénération (71 sauvegardes confirmées)

## Après modification

```text
$ python3 outils/verifier_docs.py
VERDICT PASS (48 fichiers de code, 0 erreurs)
rc=0

$ python3 outils/docs_pa.py --verif
carte complète : PASS
liens internes : PASS
HTML 5 thèmes + retour en haut : PASS 35 pages
VERDICT PASS
rc=0

$ git check-ignore .env ; echo rc=$?
.env
rc=0

$ python3 -c "import yaml; yaml.safe_load(open('.forgejo/workflows/ci.yml'))"
jobs ['tests'] ; paths-ignore présent: False

$ tests cibles après
Ran 32 tests in 11.628s — OK

$ gitleaks detect --no-git --source . --redact --no-banner --config outils/gitleaks.toml
12:25PM INF scanned ~13825838 bytes (13.83 MB) in 2.35s
12:25PM INF no leaks found
gitleaks_rc=0

$ liens internes (md/html suivis)
liens internes controles=200 casses=0
```

Critère de l'action : docs, liens et gitleaks verts, `git check-ignore .env` code 0 — mesuré vrai.
