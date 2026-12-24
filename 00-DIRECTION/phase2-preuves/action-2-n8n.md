# Preuve action 2 — pont n8n de seabiscuit dans main

Branche : `amelioration-airbag-phase2`. Base : commit action 1 `68263f8`.
Source : `bernyforce/fix-process-assistant-audit` (`rag/n8n_bridge.py`, `tests/test_n8n_bridge.py`,
`integrations/n8n/pa-bridge-workflow.json`, diff n8n de `rag/cockpit.py`). Aucun LaunchAgent, aucun fichier
LibreChat/RAGFlow, aucune preuve de la comparaison reprise.

## Avant modification

```text
fichiers n8n dans main : aucun
tests cibles avant : Ran 32 tests in 11.786s — OK
docs_pa --verif avant : carte PASS / liens PASS / VERDICT PASS
```

## Changements

- `rag/n8n_bridge.py` : pont sortant `notifier()` / `construire_evenement()`, `PA_N8N_WEBHOOK` vide par défaut = aucun appel.
- `rag/cockpit.py` : routes `GET /api/v1/health` et `POST /api/v1/ask` (en plus de l'existant).
- `tests/test_n8n_bridge.py` : 6 tests (pont désactivé, événement + exécution, panne n8n, health, ask JSON, question vide).
- `integrations/n8n/pa-bridge-workflow.json` : workflow `PaBridge01` à 4 nœuds (Webhook, Code, Respond to Webhook, note collée), tous paramétrés et connectés.
- `docs/index.md` et `docs/phases/phase-3b.md` : documentation du pont, puis régénération `outils/docs_pa.py`.
- Non repris volontairement : LaunchAgent, `outils/librechat_api.py`, `config/librechat.yaml`, tests LibreChat, preuves de comparaison RAGFlow et rapports.

Sauvegardes avant modification (safe-backup.py, SHA-256 vérifié) : `rag/cockpit.py`, `docs/index.md`,
`docs/phases/phase-3b.md`, et les fichiers `docs/**/*.md|html` avant régénération.

## Après modification

Point intermédiaire corrigé : après l'ajout de `rag/cockpit.py`, `tests.test_docs_a_jour` a signalé
`fiche plus ancienne que le code : docs/phases/phase-3b.md < rag/cockpit.py`. La fiche phase 3b a reçu la ligne
n8n dans son bloc conservé « Fichiers ajoutés » et « Changements », puis les docs ont été régénérées.

```text
$ tests n8n + cibles
Ran 38 tests in 17.490s — OK

$ python3 outils/verifier_docs.py
VERDICT PASS (49 fichiers de code, 0 erreurs)

$ python3 outils/docs_pa.py --verif
carte complète : PASS
liens internes : PASS
HTML 5 thèmes + retour en haut : PASS 36 pages
VERDICT PASS

$ contrôle du workflow
noeuds: 4 vides: [] connexions_inconnues: [] workflow_ok: True

$ essai SANS PA_N8N_WEBHOOK (faux serveur LLM + faux webhook compteur)
PA_N8N_WEBHOOK_defini: False
http_ask: 200 ok: True plan_present: True n8n_configure: False
health_n8n_configure: False appels_sortants_webhook: 0
VERDICT_ESSAI_SANS_VARIABLE: PASS

$ gitleaks detect --no-git --source . --redact --no-banner --config outils/gitleaks.toml
12:27PM INF scanned ~13847642 bytes (13.85 MB) in 2.35s
12:27PM INF no leaks found
gitleaks_rc=0

$ liens internes (md/html suivis)
liens internes controles=204 casses=0
```

Critère de l'action : tests n8n verts, essai sans variable avec 0 appel sortant et PA qui répond, 0 nœud vide
dans le workflow — mesuré vrai.
