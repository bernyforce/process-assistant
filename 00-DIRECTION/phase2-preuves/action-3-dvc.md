# Preuve action 3 — DVC dans main

Branche : `amelioration-airbag-phase2`. Base : commit action 2 `f2abce5`.
Config reprise de `bernyforce/fix-process-assistant-audit` : `.dvc/config` (remote `forgejo-vps` =
`ssh://vps/home/bf/dvc-remotes/process-assistant`), `.dvc/.gitignore`, `.dvcignore`, `data.dvc` (143 362 octets,
2 fichiers, md5 `24ac0fb2938cd9ffe67c0dab3856d8b8.dir`).

## Avant modification

```text
DVC dans main : aucun .dvc, aucun data.dvc, aucun fichier DVC suivi
dvc --version : 3.67.1
dvc status : ERROR: you are not inside of a DVC repository
tests cibles avant : Ran 38 tests in 17.441s — OK
```

## Changements

- Ajout de `.dvc/config`, `.dvc/.gitignore`, `.dvcignore`, `data.dvc` depuis la branche.
- `dvc pull` sur le corpus fictif : 3 fichiers récupérés, 2 fichiers ajoutés dans `data/`.
- `docs/index.md` : entrée DVC dans les outils transverses, puis régénération `docs/` par `outils/docs_pa.py`.

Sauvegardes avant modification (safe-backup.py, SHA-256 vérifié) : `docs/index.md` et les 73 fichiers
`docs/**/*.md|html` avant régénération.

## Après modification

```text
$ dvc status
Data and pipelines are up to date.

$ dvc status -c
Cache and remote 'forgejo-vps' are in sync.

$ fichiers suivis par DVC (liste complète)
data/collections/SharePoint-898f9cee/illisibles.json  (2 octets, contenu : [])
data/collections/SharePoint-898f9cee/index.db         (143 360 octets)

$ documents présents dans l'index (9, tous du corpus fictif Maplewood)
  Achats-Buying/ACH-104 Buying a Vehicle from a Customer.docx
  Caisse-POS/CAISSE-103 Remboursement client.jpg
  Caisse-POS/POS-CSH-003 Cash Closing Odoo.pdf
  Caisse-POS/POS-CSH-004 Cash Closing NKS.pdf
  RH-HR/HR-ONB-001 Employee Onboarding Procedure.pdf
  RH-HR/RH-ACC-101 Accueil employe saisonnier.docx
  Securite-Yard/COUR-SEC-102 Vidange des fluides.pdf
  Securite-Yard/YRD-SAF-002 Yard Safety Procedure.docx
  Securite-Yard/YRD-SAF-005 Battery Handling.pdf
total_fichiers: 9 ; total_passages: 14
aucun .env, aucun document réel, aucun fichier hors corpus fictif dans le stockage DVC.

$ restauration dans un dossier temporaire (git init + dvc pull)
3 files fetched and 2 files added
data/collections/SharePoint-898f9cee/illisibles.json  identique
data/collections/SharePoint-898f9cee/index.db         identique
nb fichiers restaures: 2

$ SHA-256 (main et restaure identiques)
4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945  illisibles.json
f345eecc6b4db599d56e8740fa1f7e942aa35e989c0e7f71d563deb5fed011c5  index.db
```

Contrôles finaux :

```text
$ tests cibles
Ran 38 tests in 17.964s — OK

$ python3 outils/verifier_docs.py
VERDICT PASS (49 fichiers de code, 0 erreurs)

$ python3 outils/docs_pa.py --verif
carte complète : PASS
liens internes : PASS
HTML 5 thèmes + retour en haut : PASS 36 pages
VERDICT PASS

$ gitleaks detect --no-git --source . --redact --no-banner --config outils/gitleaks.toml
12:29PM INF scanned ~13853379 bytes (13.85 MB) in 2.36s
12:29PM INF no leaks found
gitleaks_rc=0

$ liens internes (md/html suivis)
liens internes controles=204 casses=0
```

Critère de l'action : `dvc status` propre, restauration dans un dossier temporaire, deux fichiers identiques
au SHA-256 près, et aucun fichier réel dans le stockage (liste des 9 documents fictifs) — mesuré vrai.
