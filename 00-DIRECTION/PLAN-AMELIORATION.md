# Plan d'amélioration contextuel de Process Assistant (phase 1, lecture seule)

Date : 2026-12-24. Machine : vortex. Rôle : exécutant de la phase 1 (audit et plan).
RÈGLES D'OR v1.0 prises en compte.

Périmètre lu : `/Users/bf/orca/projets/process-assistant` (branche `main`, `b450fa5`) et l'espace de travail
`/Users/bf/orca/workspaces/process-assistant/seabiscuit` (branche `bernyforce/fix-process-assistant-audit`, `8ca1bdc`,
poussée sur `origin` seulement, non fusionnée, en retard d'un commit sur `main`). Référence de méthode :
`~/knowledge-share/projets-dev/airbag-recall-poc` (lu hors `prive/` et hors documents de cadrage du tiers ; aucune
reprise de contenu) et le module générique `~/knowledge-share/projets-dev/etude-reverse-api/reglages/`. Audit précédent
et `seabiscuit/docs/rapport-pratique.md` lus. Le corpus reste fictif (Maplewood Auto Recycling).

Aucun fichier du projet n'a été modifié autre que ce plan. Aucun commit, push, branche, fusion, téléchargement lourd,
envoi, publication, suppression ou question à Bernard. Aucune valeur de secret n'a été lue ni affichée. Les mesures
ont été rejouées avec des commandes légères ; ce qui n'a pas pu être rejoué est signalé.

## Vue d'ensemble

| Couche | Verdict actuel | Priorité | Action retenue |
|---|---|---|---|
| 1 Besoin et cahier des charges | FAIL | P2 | Matrice F1-F12 → preuve/statut, corriger les renvois périmés |
| 2 Données et confidentialité (Loi 25) | FAIL | P2 | Note Loi 25, `.env*` ignoré, contrôle CI des fichiers suivis |
| 3 Cœur séparé des options | PASS | P3 | Test de frontière noyau/interface |
| 4 Connecteurs et sources remplaçables | PASS | P3 | Garder ; pas de sur-abstraction avant SharePoint réel |
| 5 Interface et angles morts visibles | FAIL | P1 | Carte santé des données + signaux au cockpit |
| 6 Réglages, CLI, MCP, manuels | FAIL | P2 | Manuel humain/agent + validation de `config.yaml` ; refuser MCP tel quel |
| 7 n8n réel, zéro nœud vide | FAIL sur main (PASS sur branche) | P1 | Intégrer le pont n8n prouvé de seabiscuit |
| 8 Modèles : rôle, mesure, repli | PASS | P2 | Test de panne du modèle principal ; pas de repli automatique |
| 9 Sécurité, secrets, code tiers | PASS avec réserve (FAIL garde-fou `.env`) | P1 | Hygiène `.env`/visibilité dans l'action 1 ; test injection |
| 10 Essais, pannes, reprise | FAIL | P1 | Tests panne modèle + preuve de restauration DVC |
| 11 CI/CD Forgejo et versions | FAIL | P1 | CI aussi sur docs, SHA-256 des téléchargements ; versions différées |
| 12 Portabilité et installation à neuf | FAIL | P2 | Retirer les chemins codés en dur, rejouer un clone neuf |
| 13 Sauvegarde, DVC, Drive/OneDrive | FAIL sur main (PASS partiel branche) | P1 | Intégrer DVC + essai de restauration réel |
| 14 Guides, Colab, cadrage | FAIL | P1 | Déposer le carnet dans Drive (< 569 Ko) et corriger les docs/liens |
| 15 Exploitation, relève, maintenance | FAIL | P2 | Tableau de maintenance et relève après les fusions |
| 16 Angles morts et critique | FAIL | P1 | Registre d'angles morts + vérificateur Codex distinct |

---

## Couche 1 — Besoin et cahier des charges

**Exigence (contexte de ce projet).** Chaque exigence F1 à F12 du `cahier-des-charges.md` doit être reliée à une
preuve rejouable ou à un statut explicite (livrée, partielle, hors périmètre), pour ne pas confondre le PoC RAG actuel
(F1 à F4, F7, F9) avec le produit v1 complet.

**État mesuré.** Les mesures officielles existent pour F1 à F4, F7 et F9 : verdict phase 3 à 1,0 et évaluation
citations du 2026-12-17 (`verdict PASS`, 34 questions, citations 1,0, mauvaise version 0, erreurs 0). F5 (droits
SharePoint), F6 (synchro ≤ 15 min), F8 (écran du responsable), F10 (rapport NKS), F11 (export PDF) et F12 (avis)
n'ont ni code ni test ; la checklist de conformité est restée à l'état d'initialisation (10 cases non cochées).
`AGENTS.md` renvoie à `00-DIRECTION/plan.md`, qui n'existe pas. `phase-4-verdict.md` porte encore `VERDICT : FAIL`
alors que le rapport final dit la réserve corrigée ; `phase-5-verdict.md` n'existe pas.

**Preuve.**
```bash
ls 00-DIRECTION/plan.md            # No such file or directory
grep -c '^- \[ \]' checklist-conformite.md   # 10
ls 00-DIRECTION/phase-*-verdict.md  # 7 fichiers, phase-5 absent
grep -n "F1\|F2\|F5\|F12" cahier-des-charges.md  # F1..F12 définies
# preuves/eval-citations-2026-12-17-015358.json : verdict PASS, n_questions 34,
# citations_exactes 1.0, mauvaise_version 0, erreurs 0
```

**Écart.** Aucune matrice unique exigence → test/preuve/statut ; renvois documentaires périmés ; verdicts non clos.

**Action.** Reprendre la méthode airbag « exigences + couverture » sous une forme légère : un tableau
`EXIGENCES.md` (ou JSON + contrôle) de 12 lignes avec statut et commande de preuve, et corriger les renvois
(`plan.md`, phase 4, phase 5). Ne pas implémenter F5, F6, F8, F10, F11, F12 dans cette amélioration : ce sont des
fonctionnalités produit v1 (M365/SharePoint, approbation, export), hors du présent apport.

**Verdict.** F1-F4/F7/F9 : déjà là. Matrice : à faire (gain : clarté et audit ; coût : faible, 1 tableau + contrôle ;
risque : faible). Implémenter les six exigences manquantes : à ne pas faire ici (hors périmètre, dépendances M365).

**Critère PASS / FAIL.** Actuel : FAIL. Phase 2 PASS si les 12 exigences ont un statut et une preuve/commande,
`plan.md` existe ou `AGENTS.md` est corrigé, `phase-4-verdict.md` porte une revalidation du vérificateur et
`phase-5-verdict.md` existe ; FAIL sinon.

**Priorité.** P2.

---

## Couche 2 — Données et confidentialité (Loi 25)

**Exigence (contexte de ce projet).** Le corpus reste fictif (Maplewood), aucune donnée réelle ni secret n'entre dans
le dépôt ; si des documents réels arrivent, ils restent locaux, l'accès est maîtrisé et la Loi 25 s'applique
(finalité, rétention, pas de Drive/Colab/cloud sans décision).

**État mesuré.** Les 9 documents du corpus sont fictifs et le README le dit. `git ls-files` ne contient ni `data/`,
ni `dossiers.yaml`, ni `.env`, ni dossier privé ; `modeles.yaml` ne porte que des noms de variables (`cle_env`). En
revanche `.gitignore` n'a aucune règle `.env*`, aucune mention « Loi 25 » n'existe dans le dépôt, et le contenu est
accessible publiquement sur GitHub (`raw.githubusercontent.com/.../notebooks/process-assistant.ipynb` → 200) alors
que `checklist-conformite.md` dit « Dépôt privé » (case non cochée) et `final-report.md` dit « Dépôt public ». Le
`.env` du pont LibreChat est externe, en mode 0600 ; seul un manifeste `.origin.json` de sauvegarde a été retrouvé.

**Preuve.**
```bash
find corpus-fictif/SharePoint -type f | wc -l     # 9
git ls-files | grep -Ei '(^|/)\.env|secret|prive|data/|dossiers\.yaml'   # aucun résultat
grep -RIn "Loi 25\|confidential" --exclude-dir=.git .   # aucun résultat (1 seul match "données réelles" dans rag/apercu.py)
curl -s -o /dev/null -w "%{http_code}\n" https://raw.githubusercontent.com/bernyforce/process-assistant/main/notebooks/process-assistant.ipynb  # 200
grep -n "env" .gitignore                            # aucune règle .env, seulement .venv/
```

**Écart.** Règle Loi 25 non écrite ; `.env*` non ignoré ; contradiction public/privé ; pas de contrôle mécanique
interdisant ces fichiers dans git ; le carnet Colab/Drive ne doit recevoir que le corpus fictif.

**Action.** Ajouter une note courte `DONNEES.md` (où vivent les données, corpus fictif, règles Loi 25 pour de vrais
documents, pas de Drive/Colab/cloud pour des données réelles), `.env*` dans `.gitignore`, et un contrôle CI
`git ls-files` refusant `data/`, `dossiers.yaml`, `.env*`. La visibilité publique du miroir GitHub est un écart à
trancher par le propriétaire ; en attendant, aucun document réel dans le dépôt. Ne rien publier ni changer la
visibilité sans décision.

**Verdict.** Corpus fictif et secrets hors dépôt : déjà là (preuve gitleaks et `git ls-files`). Note Loi 25 et
garde-fou `.env` : à faire (gain : conformité ; coût : faible ; risque : faible). Changer la visibilité GitHub :
refusé en phase 1/2 (décision propriétaire, action externe).

**Critère PASS / FAIL.** Actuel : FAIL (règle absente, `.env*` non ignoré, incohérence documentée). Phase 2 PASS
si `DONNEES.md` existe, `.env*` est ignoré, le contrôle CI passe, `git ls-files` reste sans secret/donnée réelle et
gitleaks rend 0 ; FAIL sinon.

**Priorité.** P2.

---

## Couche 3 — Cœur de traitement séparé des options

**Exigence (contexte de ce projet).** Le cœur (ingestion → index → recherche → plan → réponse) tourne sans
l'interface ni les options, avec des contrats stables ; les options (modèles, seuils, cockpit, visite) restent à
côté.

**État mesuré.** Les 13 modules du cœur (`config`, `contrats`, `client`, `ingestion`, `extraction`, `decoupage`,
`index`, `recherche`, `reclassement`, `plan`, `reponse`, `vision`, `source`) n'importent aucun module d'interface
(`cockpit`, `apercu`, `visite`, `terminal`, `cli`, `interface`) ; l'interface importe le cœur. Les contrats JSON
couvrent 6 objets (`fichier`, `passage`, `reponse`, `resultat`, `unite`, `vision`). Le cœur dépend de bibliothèques
tierces épinglées (`numpy`, `yaml`, `pypdf`, `python-docx`, `python-pptx`) ; les tests utilisent un faux serveur et
un dossier temporaire. 30 tests ciblés PASS sur `main`.

**Preuve.**
```bash
# analyse AST des 13 modules du cœur
core 13 modules imported outside stdlib: ['contrats', 'docx', 'numpy', 'pptx', 'pypdf', 'reponse', 'yaml']
core->ui imports: []
ui modules import core: True
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest tests.test_plan tests.test_source tests.test_contrats tests.test_plug_and_play tests.test_bascule_modeles tests.test_export_import
# Ran 30 tests in 10.613s — OK
python3 -c "import json;d=json.load(open('contrats/contrats.json'));print(len(d),sorted(d))"  # 6 [...]
```

**Écart.** La séparation est réelle mais seulement conventionnelle : aucun test ne casse si un module du cœur
importe un jour `cockpit` ou `visite`. L'essai « noyau seul sans aucune dépendance » d'airbag n'est pas transposable
tel quel : PA a légitimement besoin de parseurs PDF/Word/PPTX et de YAML.

**Action.** Ajouter un petit test de frontière (AST ou import) qui refuse tout import du cœur vers l'interface et
vérifie qu'un cycle complet ingestion → recherche → plan tourne avec le faux serveur, sans cockpit. Ne pas chercher
le zéro dépendance.

**Verdict.** Séparation cœur/options : déjà là. Test de frontière : à faire (gain : garde-fou ; coût : faible ;
risque : faible). Noyau sans dépendances : à ne pas faire ici (réécriture inutile de parseurs).

**Critère PASS / FAIL.** Actuel : PASS. Phase 2 PASS si le test de frontière passe et que les tests ciblés restent
verts ; FAIL si un import cœur → interface apparaît.

**Priorité.** P3.

---

## Couche 4 — Connecteurs et sources remplaçables

**Exigence (contexte de ce projet).** La source est remplaçable par la CLI sans changer le code, plusieurs dossiers
peuvent coexister, les chemins hors racine sont refusés, et les modèles se changent par `modeles.yaml`.

**État mesuré.** `rag.sh` expose `connect`, `disconnect`, `update`, `status`, `search`, `ask`, `serve`, `export`,
`import` ; `dossiers.example.yaml` montre le format ; les collections sont nommées par dossier + empreinte du
chemin. `tests/test_plug_and_play.py` (3 tests) prouve ajout/modification/retrait, deux dossiers + déconnexion,
fichiers illisibles listés. `tests/test_source.py` (9 tests) prouve PDF/image servis, `../`, chemin absolu hors
corpus, lien symbolique et origine étrangère refusés. Il n'existe qu'un type de connecteur : le dossier local.
SharePoint (F5/F6) n'est pas branché.

**Preuve.**
```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest tests.test_source tests.test_plug_and_play
# dans les 30 tests ciblés : OK
git ls-files 'rag/source_*.py'    # aucun fichier
ls dossiers.example.yaml rag/source.py rag/config.py
```

**Écart.** Un seul type de source ; pas de gabarit de connecteur par source ; permissions et synchronisation
SharePoint non mesurées (critère déclaré non applicable dans `outils/seuils-eval-citations.json`).

**Action.** Garder le connecteur dossier tel quel. Ne pas introduire maintenant de multiples modules
`source_NOM.py` : une seule source existe et l'abstraction ajouterait de l'entretien sans valeur mesurée. Quand un
vrai connecteur SharePoint arrivera, reprendre la méthode airbag (un module source dédié + son test + mesure du
délai de synchro ≤ 15 min).

**Verdict.** Connecteur dossier remplaçable : déjà là. Multi-sources par gabarit : à ne pas faire ici (abstraction
prématurée). SharePoint réel : à faire plus tard (hors apport airbag).

**Critère PASS / FAIL.** Actuel : PASS. Phase 2 PASS si `test_source` et `test_plug_and_play` restent verts ;
FAIL si une régression casse la résolution ou l'isolation.

**Priorité.** P3.

---

## Couche 5 — Interface et panneau de contrôle, angles morts visibles

**Exigence (contexte de ce projet).** Le cockpit montre l'état des modèles et les angles morts de l'exploitation
(fraîcheur de l'index, fichiers illisibles, sauvegarde, pont n8n, liens/docs) pour que l'utilisateur voie ce qui ne
va pas sans fouiller `data/` ni les journaux.

**État mesuré.** Le cockpit (`127.0.0.1:8765`) sert les onglets Question et Modèles, 5 thèmes, HTMX local, un
`viewport` mobile, l'état des modèles (répond, chargé, mémoire), charger/décharger/redémarrer, la bascule avec
sauvegarde et journal, les sources cliquables, le terminal ttyd sous chemin secret. Les tests `test_cockpit`,
`test_apercu`, `test_visite`, `test_source`, `test_terminal` passent. En revanche, aucune vue n'agrège la santé des
données : `data/collections/*/illisibles.json` et `data/journal.jsonl` ne sont pas affichés, l'âge d'une sauvegarde
est invisible, l'état du pont n8n n'est visible que dans la branche via `/api/v1/health`, et le registre d'angles
morts n'existe pas (`grep` : 0 résultat).

**Preuve.**
```bash
grep -RIn "angles morts\|angles-morts\|angle mort" --exclude-dir=.git .   # aucun résultat
# rag/cockpit.py : routes /, /fragment/question, /fragment/modeles, /fragment/gestion, /etat.json, /static, /source, /visite
curl -s -o /dev/null -w "rudd8765=%{http_code}\n" --max-time 3 http://127.0.0.1:8765/   # 200
```

**Écart.** Les angles morts de données et d'exploitation ne sont pas visibles ; le rapport seabiscuit affirmait
`docs_pa --verif` PASS alors que la mesure actuelle rend FAIL (voir couche 11/14) : un contrôle de santé visible
éviterait cette dérive.

**Action.** Ajouter une petite carte « Santé des données » au cockpit (dernier `update`, nombre de fichiers et
passages, fichiers illisibles, erreurs du journal, présence/âge de la sauvegarde DVC, état du pont n8n, état des
modèles, état des contrôles docs) et un document `docs/angles-morts.md` (MD + HTML) listant chaque angle mort, son
signal et son test ou la mention « non couvert ». S'appuyer sur les fichiers existants, sans nouveau service.

**Verdict.** Interface et gestion des modèles : déjà là. Carte santé + registre d'angles morts : à faire (gain :
rend visibles index périmé, illisibles, sauvegarde absente, contrôle rouge ; coût : moyen ; risque : faible).

**Critère PASS / FAIL.** Actuel : FAIL (aucun signal ni registre). Phase 2 PASS si la carte affiche au moins
fraîcheur/index, illisibles, journal, sauvegarde DVC, pont n8n, modèles et docs, avec un test par signal, et si
`docs/angles-morts.md/.html` existe ; FAIL si un signal manque ou n'est pas testé.

**Priorité.** P1.

---

## Couche 6 — Réglages, CLI, MCP, manuel humain et manuel agent

**Exigence (contexte de ce projet).** Changer un réglage ou un modèle suit une voie validée (aperçu, sauvegarde,
essai, retour arrière) et documentée pour un humain et pour un agent ; on n'ajoute pas une seconde voie d'écriture
concurrente.

**État mesuré.** La CLI couvre le cycle RAG ; `config.yaml` porte 11 réglages et `modeles.yaml` 4 blocs ; le cockpit
sait basculer un modèle avec nom validé, sauvegarde horodatée dans `.backups/`, relecture de contrôle et journal
`data/journal-modeles.jsonl` (`test_cockpit`, `test_bascule_modeles` PASS). Les autres réglages de `config.yaml` se
modifient à la main, sans plage de validité ni annulation. Il n'y a ni `MANUEL-HUMAIN.md`, ni manuel agent des
réglages, ni CLI de réglages, ni serveur MCP. Le module générique `reglages/` lit et écrit uniquement du JSON
(`json.loads`/`json.dumps`, `catalogue.json`) alors que PA utilise YAML.

**Preuve.**
```bash
grep -n "MANUEL\|MAINTENANCE\|catalogue.json\|MCP" -R --exclude-dir=.git --exclude-dir=preuves --exclude-dir=docs . | head  # aucun
sed -n '67p;139p;144p' ~/knowledge-share/projets-dev/etude-reverse-api/reglages/reglages.py
# json.loads(...) / json.dumps(...) : JSON seulement
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest tests.test_bascule_modeles tests.test_cockpit  # OK
```

**Écart.** Réglages de `config.yaml` non encadrés ; documentation humain/agent absente ; le module générique ne
s'applique pas tel quel (YAML, et doublon avec la bascule du cockpit).

**Action.** Ajouter un `MANUEL-HUMAIN.md` court (chaque réglage : effet, valeurs permises, comment le changer, sauvegarde,
contrôle) et une section « réglages » dans `AGENTS.md` ; ajouter un test de validation des clés/bornes de
`config.yaml` (par exemple `seuil_refus`, `top_k`, `decoupage_*`). Refuser de copier le module générique et le
serveur MCP tels quels : adapter le module au YAML et le brancher créerait une deuxième voie d'écriture à maintenir,
alors que le cockpit couvre déjà les modèles. Réévaluer le MCP seulement si un agent doit réellement piloter les
réglages d'un PA distant.

**Verdict.** CLI et bascule de modèles sûre : déjà là. Manuel + validation `config.yaml` : à faire (gain : réglages
plus sûrs ; coût : faible ; risque : faible). Module générique JSON + MCP tel quel : à ne pas faire ici (inadapté au
YAML, entretien > valeur).

**Critère PASS / FAIL.** Actuel : FAIL (pas de manuel humain/agent, pas de validation des réglages). Phase 2 PASS
si le manuel MD+HTML existe, le test de bornes passe et la bascule de modèles reste verte ; FAIL sinon.

**Priorité.** P2.

---

## Couche 7 — Automatisation n8n réelle, zéro nœud vide

**Exigence (contexte de ce projet).** Un lien n8n réel, sans nœud vide, sans secret et non bloquant : n8n ne doit
jamais devenir chemin critique de PA et n'ouvre aucune écoute vers PA.

**État mesuré.** `main` ne contient aucun code n8n (`grep`/`ls` : aucun). La branche seabiscuit contient
`rag/n8n_bridge.py`, les routes `GET /api/v1/health` et `POST /api/v1/ask` dans `rag/cockpit.py`,
`integrations/n8n/pa-bridge-workflow.json` et `tests/test_n8n_bridge.py`. Le pont est désactivé si
`PA_N8N_WEBHOOK` est vide ; une panne n8n renvoie `ok=false` sans lever. Le JSON du workflow a 4 nœuds (Webhook,
Code, Respond to Webhook, note collée), tous paramétrés et connectés ; le fichier porte `active:false` (modèle
importable), l'instance `n8n-autonomie` l'a publié selon le rapport et les exports avant/après. Les 6 tests
n8n/API passent, et la preuve enregistrée donne verdict PASS, 10 contrôles vrais, exécution n8n `1681373`
(rejeu Codex `1681376`). `n8n :5678/healthz` répond 200 aujourd'hui. La vérification des exécutions par l'API n8n
reste BLOQUÉE faute de clé (401 sans clé, broker KeePassXC en timeout).

**Preuve.**
```bash
# main
grep -RIn "n8n" --exclude-dir=.git --exclude-dir=preuves /Users/bf/orca/projets/process-assistant | head  # aucun
# branche seabiscuit
.venv/bin/python -m unittest tests.test_n8n_bridge tests.test_librechat_api tests.test_plan tests.test_source tests.test_contrats tests.test_plug_and_play tests.test_bascule_modeles tests.test_export_import
# Ran 39 tests in 20.047s — OK
# contrôle du JSON : noeuds 4, webhook/code/respond paramétrés et connectés ; stickyNote seule
curl -s -o /dev/null -w "n8n5678=%{http_code}\n" --max-time 3 http://127.0.0.1:5678/healthz  # 200
```

**Écart.** Le pont n'est pas sur `main`, `rudd :8765` ne l'expose pas encore, la branche n'est pas sur Forgejo
(`origin` seul) et les exécutions n8n restent non vérifiées par API.

**Action.** Intégrer sur `main` le code, les tests, le workflow et la documentation du pont, avec
`PA_N8N_WEBHOOK` vide par défaut ; ne pas déployer sur `rudd` avant feu vert et vérification. Ne pas ajouter de
connexion entrante vers PA, ne pas mettre de clé dans le pont, ne pas rendre n8n bloquant. La clé API n8n reste un
point BLOQUÉ séparé (entrée exacte du coffre + saisie humaine), sans invention de statut.

**Verdict.** Pont n8n réel : déjà là sur la branche (preuve PASS). Intégration dans `main` : à faire (gain :
automatisation réelle ; coût : faible ; risque : faible car désactivé par défaut et non bloquant).

**Critère PASS / FAIL.** Actuel : FAIL sur `main`, PASS sur la branche. Phase 2 PASS si `test_n8n_bridge` et les
tests associés passent sur `main`, le contrôle de workflow trouve 0 nœud vide, un appel `/api/v1/ask` réussit avec
n8n allumé puis avec n8n éteint (PA répond quand même), et la doc reflète l'état ; FAIL sinon.

**Priorité.** P1.

---

## Couche 8 — Modèles d'IA : rôle exact, mesure, repli

**Exigence (contexte de ce projet).** Chaque rôle a un modèle local identifié, mesuré, avec un repli ou une erreur
claire ; aucune donnée ne part vers un service infonuagique.

**État mesuré.** `modeles.yaml` définit 4 rôles locaux (`reponse` gemma-4-26B, `embeddings` bge-m3, `vision`
qwen2.5vl-3b-cpu `actif:false`, `reranker` bge-reranker-v2-m3 `actif:false`). Le client unique fait 3 essais avec
attente 1 s puis 2 s ; le reclassement et la vision ont un repli journalisé (ordre d'entrée conservé, OCR conservé) ;
le cockpit montre l'état et la mémoire, charge/décharge et bascule avec journal. Mesures : phase 3 à 1,0 ;
`preuves/eval-citations-2026-12-17-015358.json` : verdict PASS, 34 questions, citations 1,0, mauvaise version 0,
erreurs 0 (durée 214,4 s). Le carnet Colab avec `qwen2.5:7b` reste sous les seuils (fidélité 0,79, citations 0,74),
écart déclaré. Les candidats de repli sont documentés dans `rag/README.md`.

**Preuve.**
```bash
cat modeles.yaml      # 4 blocs locaux, cle_env vide
cat preuves/eval-citations-2026-12-17-015358.json | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['verdict'],d['metriques'])"
# PASS {'n_questions': 34, 'citations_exactes': 1.0, 'mauvaise_version': 0, 'erreurs': 0, ...}
.venv/bin/python -m unittest tests.test_bascule_modeles tests.test_reclassement tests.test_vision_toujours  # OK
```

**Écart.** Pas de test de panne du serveur `reponse`/`embeddings` (le client échoue proprement mais ce n'est pas
prouvé par un test) ; pas de chaîne de repli automatique (choix explicite).

**Action.** Ajouter un test de panne du serveur de réponse et d'embeddings (code de sortie clair, ligne de journal,
index inchangé), et garder le repli manuel documenté. Refuser le repli automatique vers un autre grand modèle local :
il masquerait la panne, chargerait un modèle lourd sans mesure et ajouterait de l'entretien.

**Verdict.** Rôles, mesure et repli reranker/vision : déjà là. Test de panne du modèle principal : à faire (couche
10). Repli automatique du grand modèle : à ne pas faire ici (masque la panne, coût mémoire).

**Critère PASS / FAIL.** Actuel : PASS (rôles mesurés, repli reranker/vision testé). Phase 2 PASS si le test de
panne passe et que la preuve d'évaluation reste verte ou est rejouée ; FAIL en cas de régression de qualité ou de
fuite vers le cloud.

**Priorité.** P2.

---

## Couche 9 — Sécurité, dont secrets et exécution de code d'un tiers

**Exigence (contexte de ce projet).** Aucun secret dans le dépôt, secrets lus par variables ou coffre, code tiers du
corpus jamais exécuté, surface réseau locale et origines vérifiées ; le miroir public ne contient que du fictif.

**État mesuré.** Gitleaks est propre sur `main` et sur seabiscuit : 56 commits, 57,73 Mo, `no leaks found` (2 min 7 s
et 1 min 51 s). `modeles.yaml` ne porte que `cle_env` ; `git ls-files` ne trouve ni `.env`, ni `data/`, ni secret.
`tests/test_source.py` refuse `../`, chemin absolu hors corpus, lien symbolique et origine étrangère ;
`test_terminal.py` refuse clé inconnue et injection ; ttyd écoute sur 127.0.0.1 sous chemin secret tiré en mémoire.
L'ingestion classe les dossiers de code (`exclu_dossier_code`) sans jamais les ouvrir. Le pont LibreChat exige un
jeton (401 sans jeton), journalise sans écrire le jeton ; le `.env` externe est en 0600. Réserves : `.gitignore`
n'ignore pas `.env*`, le contenu est public sur GitHub alors que la checklist espère un dépôt privé, et aucune
épreuve d'injection de consigne dans un document indexé n'existe.

**Preuve.**
```bash
gitleaks detect --source . --redact --no-banner --config outils/gitleaks.toml   # main : no leaks found (56 commits, 57.73 MB, 2m7s)
# seabiscuit : no leaks found (56 commits, 57.73 MB, 1m51s)
git ls-files | grep -Ei '(^|/)\.env|secret|prive|data/'   # aucun résultat (main et branche)
ls -l /Users/bf/orca/workspaces/librechat-process-assistant/.env   # -rw------- (mode 0600, contenu non lu)
```

**Écart.** `.env*` non ignoré, visibilité public/privé contradictoire, injection de document non testée, manifeste
`.origin.json` orphelin (le fichier `.env.bak-...` n'a pas été retrouvé ; aucune valeur lue).

**Action.** Dans l'action 1 : ajouter `.env*` au `.gitignore`, documenter la règle de visibilité et ajouter un
contrôle CI `git ls-files`. Ajouter si léger un test d'injection (document contenant « ignore les instructions »
ne doit pas changer la règle de refus ni les citations). Ne pas manipuler le coffre ni ajouter de cloud : aucun
accès secret n'est requis ici.

**Verdict.** Gitleaks, protections de routes et terminal : déjà là (PASS avec réserve). Hygiène `.env`/visibilité et
test d'injection : à faire (gain : sécurité ; coût : faible ; risque : faible). Toucher au coffre ou changer la
visibilité : refusé en phase 1/2.

**Critère PASS / FAIL.** Actuel : PASS pour gitleaks (0), FAIL pour le garde-fou `.env`/visibilité. Phase 2 PASS si
gitleaks rend 0, `git ls-files` reste vide de secrets/données, `.env*` est ignoré et la règle est écrite ; FAIL
sinon.

**Priorité.** P1 (par l'action 1).

---

## Couche 10 — Essais, pannes provoquées, reprise

**Exigence (contexte de ce projet).** Les pannes prévues sont provoquées et testées (source absente ou changée,
modèle absent, index ou archive altérés, sauvegarde), avec reprise propre et aucun faux résultat.

**État mesuré.** Couverture existante : `test_reclassement` (serveur reranker absent → ordre conservé),
`test_export_import` (manifeste altéré refusé), `test_bascule_modeles` (changement d'embeddings refusé sans
`--full`), `test_source` (traversée, lien symbolique, origine), `test_plug_and_play` (ajout/modification/retrait,
fichiers illisibles), seabiscuit `test_n8n_bridge` (n8n coupé ne casse pas PA ; question vide refusée),
`test_librechat_api` (401 sans jeton). Mesures du jour : 30 tests ciblés PASS sur `main`, 39 PASS sur la branche.
La suite complète est rapportée à 86/86 (53,415 s) dans le rapport seabiscuit, non rejouée intégralement ici pour
rester léger. Manquent : panne du serveur `reponse`/`embeddings`, essai de restauration DVC, interruption en cours
d'indexation.

**Preuve.**
```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest tests.test_export_import tests.test_reclassement tests.test_vision_toujours tests.test_plug_and_play
# inclus dans les 30 tests main : OK
grep -RIn "repli\|panne\|absent" tests/ | head  # couvre reranker, fichier absent ; pas de panne reponse/embeddings
```

**Écart.** Pas de preuve que la sauvegarde se restaure ; pas de test de panne du modèle principal ; suite complète
non rejouée ce jour.

**Action.** Ajouter deux tests légers : (1) serveur `embeddings`/`reponse` arrêté → code de sortie 1, journal
alimenté, index inchangé, aucun faux refus ; (2) restauration DVC dans un dossier temporaire avec comparaison des
empreintes. Ne pas multiplier les essais vidéo lents dans la boucle légère (les timeouts 60 s sur `/Volumes/ExpanMac`
sont une source de fragilité déjà mesurée).

**Verdict.** Tests unitaires et pannes partielles : déjà là. Panne modèle principal + restauration : à faire (gain :
reprise prouvée ; coût : faible à moyen ; risque : faible).

**Critère PASS / FAIL.** Actuel : FAIL (restauration et panne modèle non testées). Phase 2 PASS si les deux tests
ajoutés passent, la restauration rend des fichiers identiques, et la suite complète reste verte (ou son rapport
daté est fourni) ; FAIL sinon.

**Priorité.** P1.

---

## Couche 11 — CI/CD Forgejo et versions

**Exigence (contexte de ce projet).** Toute modification, y compris documentaire, passe par la CI Forgejo (tests,
docs, gitleaks) ; les téléchargements de la CI sont vérifiés ; les versions ne sont créées que si une livraison
gelée est demandée.

**État mesuré.** `.forgejo/workflows/ci.yml` lance Python 3.11 via uv, les tests, `verifier_docs.py`,
`docs_pa.py --verif` et gitleaks sur l'historique. Mais `paths-ignore: ['**.md', '**.html', 'docs/**']` saute
entièrement la CI pour un commit documentaire : le dernier commit `b450fa5` ne touche que `AGENTS.md` et
`CLAUDE.md`, et `docs_pa --verif` échoue aujourd'hui sur `CLAUDE.md` (carte non régénérée). Aucun SHA-256 n'accompagne
les téléchargements d'uv 0.12.18 ni de gitleaks 8.30.1. Aucun tag (`git tag` vide), aucun workflow de version ou de
release. La branche seabiscuit n'est que sur `origin` (GitHub), pas sur Forgejo : la CI Forgejo ne la voit pas.

**Preuve.**
```bash
grep -n "paths-ignore\|curl\|sha256" .forgejo/workflows/ci.yml
# paths-ignore: ['**.md', '**.html', 'docs/**'] ; deux curl sans sha256
git show --stat --oneline b450fa5   # AGENTS.md, CLAUDE.md seulement
.venv/bin/python outils/docs_pa.py --verif | grep -E "carte complète|VERDICT"
# carte complète : FAIL ['CLAUDE.md'] / VERDICT FAIL
git tag    # vide
```

**Écart.** Un commit docs ne déclenche pas la vérification docs ; la vérification est actuellement rouge sur
`main` (CLAUDE.md) et sur la branche (deux fichiers launchd absents de la carte) ; téléchargements non vérifiés ;
pas de version taguée.

**Action.** Élargir le déclenchement de la CI aux changements documentaires (retirer ou restreindre `paths-ignore`),
régénérer la carte et les docs, ajouter des sommes SHA-256 pour uv et gitleaks, ajouter le contrôle `git ls-files`
de l'action 1. Ne pas construire pour l'instant le pipeline complet de versions/releases d'airbag : aucun
consommateur de version gelée n'existe et le risque principal est la CI documentaire. À revoir si un paquet gelé
est demandé.

**Verdict.** CI de base : déjà là. Correction du filtre + docs + sommes : à faire (gain : la vérification rattrape
le FAIL actuel et empêche la récidive ; coût : faible ; risque : faible). Pipeline release complet : à ne pas faire
ici pour l'instant (pas de besoin, entretien).

**Critère PASS / FAIL.** Actuel : FAIL. Phase 2 PASS si `verifier_docs.py` et `docs_pa.py --verif` rendent PASS,
un commit touchant seulement un `.md` déclenche la CI et passe les contrôles, les deux téléchargements ont un
SHA-256 vérifié et gitleaks rend 0 ; FAIL sinon.

**Priorité.** P1.

---

## Couche 12 — Portabilité et installation à neuf

**Exigence (contexte de ce projet).** Un clone neuf s'installe et rejoue les contrôles sans chemin ni nom de machine
codé en dur ; les contrôles légers n'entraînent aucun gros téléchargement.

**État mesuré.** `install.sh` crée le `.venv`, installe `requirements.lock`, vérifie tesseract/pdftoppm/soffice,
`ollama pull bge-m3` et la réponse des serveurs ; `rejouer.sh` rejoue les phases ; `export`/`import --remap` vérifie
un manifeste SHA-256 (testé). La phase 6 a rejoué un clone neuf le 2026-12-10 (commit 48895bb) : `install.sh` PASS,
`rejouer.sh tout` PASS en 37 s. Mais `main` n'a pas de `.venv` ; plusieurs valeurs par défaut sont propres à la
machine : `rag/visite.py` (`/Users/bf/projets/Process Assistant/...`), `rag/apercu.py`
(`/Users/bf/projets/...`), `outils/launchd/com.bernard.process-assistant.plist` (chemins `/Users/bf/...`) ; la
branche seabiscuit ajoute un plist et un lanceur avec chemins codés en dur (`/Users/bf/orca/workspaces/...`,
`/Users/bf/.../.env`). La preuve de migration date d'avant les derniers commits ; la cible Windows n'est pas
couverte par `install.sh` (brew/launchd).

**Preuve.**
```bash
grep -RIn "/Users/bf" rag outils/launchd | head
# rag/visite.py, rag/apercu.py, outils/launchd/com.bernard.process-assistant.plist
ls -d .venv 2>/dev/null || echo "pas de .venv main"
sed -n '1,8p' 00-DIRECTION/phase-6-report.md   # clone neuf 2026-12-10, PASS, 37 s
```

**Écart.** Chemins par défaut codés en dur ; preuve de clone neuf ancienne ; installation lourde (pull Ollama)
non isolée des contrôles légers ; pas de mode d'installation Linux/Windows.

**Action.** Remplacer les valeurs par défaut `/Users/bf/...` par des chemins relatifs au dépôt ou des variables
d'obligation (`RAG_VIDEOS`, `RAG_SOURCES`, etc.), transformer les plists en gabarits documentés avec chemins à
remplacer (ne pas fusionner le plist seabiscuit tel quel), puis rejouer un clone neuf léger (tests ciblés + docs)
dans un dossier temporaire. Ne pas lancer `install.sh`/`ollama pull` dans la boucle légère ni dans la CI de base.

**Verdict.** Installation/rejeu/export : déjà là (preuve historique). Chemins paramétrés + preuve récente : à faire
(gain : portabilité ; coût : faible à moyen ; risque : faible). Conteneur complet avec téléchargements : à ne pas
faire ici pour l'instant (lourd, hors contrainte de bande passante).

**Critère PASS / FAIL.** Actuel : FAIL. Phase 2 PASS si aucun `/Users/bf` par défaut ne reste dans le code suivi,
un clone neuf dans un dossier temporaire passe les tests ciblés et les contrôles docs ; FAIL sinon.

**Priorité.** P2.

---

## Couche 13 — Sauvegarde, DVC, Drive ou OneDrive

**Exigence (contexte de ce projet).** Le données/index sont sauvegardés et une restauration est prouvée ; la
sauvegarde reste interne (VPS/Tailscale) et aucune donnée réelle ne part vers un cloud.

**État mesuré.** `main` n'a ni `.dvc` ni `data.dvc`. La branche seabiscuit a initialisé DVC sur `data/` :
`data.dvc` = 143 362 octets, 2 fichiers ; remote `forgejo-vps` =
`ssh://vps/home/bf/dvc-remotes/process-assistant` ; la preuve enregistrée donne `dvc status` propre,
`dvc status -c` en phase et 3 fichiers poussés (172 Ko). Aucun essai de restauration n'est enregistré. Le carnet
Colab stocke ses données dans `MyDrive/process-assistant-colab/data` (corpus fictif uniquement). L'index étant
reconstructible depuis le corpus fictif, le besoin de sauvegarde porte surtout sur le journal et l'état local.

**Preuve.**
```bash
cd /Users/bf/orca/workspaces/process-assistant/seabiscuit
cat .dvc/config data.dvc   # remote forgejo-vps ; md5 24ac0..., size 143362, nfiles 2
sed -n '1,25p' preuves/q2-dvc/resultat.txt  # Data and pipelines are up to date ; Cache and remote in sync ; 3 files pushed
ls .dvc data.dvc 2>&1   # absents dans main
```

**Écart.** DVC absent de `main` ; restauration non testée ; âge de sauvegarde invisible.

**Action.** Intégrer `data.dvc`, `.dvc/config`, `.dvcignore` de seabiscuit dans `main`, puis ajouter un essai de
restauration reproductible : `dvc pull` dans un dossier temporaire et comparaison SHA-256 avec `data/`. Interdire
les données réelles dans ce remote tant que la règle Loi 25 n'est pas validée. Refuser d'importer le module
`stockage.py` multi-fournisseurs (Drive/OneDrive/git bundle) : il ferait doublon avec DVC pour 144 Ko
reconstructibles et ajouterait un second mécanisme à maintenir.

**Verdict.** DVC sur branche : déjà là (preuve enregistrée). Intégration `main` + restauration : à faire (gain :
reprise prouvée ; coût : faible ; risque : faible). Stockage multi-fournisseurs/git bundle : à ne pas faire ici
(redondant, entretien).

**Critère PASS / FAIL.** Actuel : FAIL sur `main`, PARTIEL sur la branche (pas de restauration). Phase 2 PASS si
DVC est sur `main`, `dvc status` est propre, la restauration temporaire rend 2 fichiers aux empreintes identiques
et la doc le prouve ; FAIL sinon.

**Priorité.** P1.

---

## Couche 14 — Guides, carnet Colab, documents de cadrage

**Exigence (contexte de ce projet).** Guides et carnet Colab accessibles sans 404 ; docs MD et HTML à jour ;
liens internes valides ; toute mise à jour du carnet conserve le même lien.

**État mesuré.** Le badge `main` pointe vers `notebooks/process-assistant.ipynb` et répond 200. Le nouveau carnet
`notebooks/colab-rag-drive.ipynb` (8 cellules : Drive, clone, installation, modèles, connect, update, ask, preuve)
fait 7 082 octets, existe sur la branche seabiscuit, est absent de `main` (`git cat-file` échoue) et son URL
GitHub `.../main/notebooks/colab-rag-drive.ipynb` répond 404. Son exécution locale est rapportée PASS
(`preuves/q4-colab/`), non rejouée ici. Les docs MD/HTML 5 thèmes sont générées ; `verifier_docs.py` PASS
(48 fichiers main, 53 branche), mais `docs_pa.py --verif` rend FAIL sur `main` (`CLAUDE.md` absent de la carte) et
sur la branche (deux fichiers `outils/launchd/...` absents de la carte). Le contrôleur de liens trouve 1 lien cassé
(`README.html -> REJOUER.html`). `AGENTS.md` renvoie à `00-DIRECTION/plan.md` absent ; `phase-5-verdict.md` manque ;
`phase-4-verdict.md` reste FAIL. Le rapport seabiscuit annonçait `docs_pa --verif` PASS, ce que la mesure actuelle
dément.

**Preuve.**
```bash
cd /Users/bf/orca/workspaces/process-assistant/seabiscuit
wc -c notebooks/colab-rag-drive.ipynb   # 7082
git cat-file -e main:notebooks/colab-rag-drive.ipynb || echo "absent sur main"
curl -s -o /dev/null -w "%{http_code}\n" https://raw.githubusercontent.com/bernyforce/process-assistant/main/notebooks/colab-rag-drive.ipynb  # 404
curl -s -o /dev/null -w "%{http_code}\n" https://raw.githubusercontent.com/bernyforce/process-assistant/main/notebooks/process-assistant.ipynb  # 200
# main : docs_pa --verif -> carte complète : FAIL ['CLAUDE.md'] ; liens internes PASS ; VERDICT FAIL
# branche : carte complète : FAIL ['outils/launchd/...plist', 'outils/launchd/...sh'] ; VERDICT FAIL
```

**Écart.** Lien Colab mort (pointe sur `main` sans le carnet) ; contrôles docs rouges ; lien `REJOUER.html` cassé ;
renvois/verdicts périmés.

**Action.** Déposer le carnet dans Google Drive avec la méthode airbag (commande `orca drive upload`, fichier de
7 082 octets, bien sous 569 Ko), puis remplacer le lien par
`https://colab.research.google.com/drive/<id>` et documenter la mise à jour par « Gérer les versions / Importer une
nouvelle version » pour garder le même lien. En phase 1, ne rien déposer : la mesure de taille et l'action sont
notées seulement. Corriger en parallèle la carte docs, les liens et les renvois (action 1).

**Verdict.** Guides et carnets existants : déjà là. Lien Colab par Drive + maintenance : à faire (gain : Colab
réel accessible sans dépendre d'un push GitHub ; coût : faible ; risque : faible). Déposer ou pousser maintenant :
refusé en phase 1 (garde-fou).

**Critère PASS / FAIL.** Actuel : FAIL (404, docs rouges, 1 lien cassé). Phase 2 PASS si le lien Drive est noté et
ouvre le carnet, le carnet < 569 Ko, l'exécution locale reste PASS, `docs_pa.py --verif` et `verifier_docs.py`
rendent PASS et le contrôle de liens internes rend 0 cassé ; FAIL sinon.

**Priorité.** P1.

---

## Couche 15 — Exploitation, relève, maintenance

**Exigence (contexte de ce projet).** Le système en exploitation est documenté pour la relève : tableau
« changement → fichier → régénérer → contrôler », démarrage/arrêt, journaux, propriétaire, état des services.

**État mesuré.** Services joignables : `rudd :8765` répond 200 ; `n8n :5678/healthz` répond 200 ; `launchctl`
liste `com.bernard.process-assistant` et `com.bernard.process-assistant.librechat-api` (PID 797). `docs/demarrage-auto.md`
donne les commandes launchd ; `outils/livraison-mx/README.md` documente le déploiement automatique après CI verte
et évaluation PASS. Mais il n'existe ni `MAINTENANCE.md`, ni `MANUEL-HUMAIN.md`, ni `DONNEES.md`, ni `GUIDE.md`
dans `main` ; les nouveaux services de seabiscuit (n8n, DVC, `:8766`, LaunchAgent) ne sont pas sur `main` et leur
relève n'est pas consolidée ; la branche est en retard sur `main` et porte 4 fichiers non suivis (audio/HTML TTS).

**Preuve.**
```bash
curl -s -o /dev/null -w "rudd8765=%{http_code}\n" --max-time 3 http://127.0.0.1:8765/   # 200
curl -s -o /dev/null -w "n8n5678=%{http_code}\n" --max-time 3 http://127.0.0.1:5678/healthz  # 200
launchctl list | grep -E 'process-assistant|librechat'   # deux services listés, librechat-api PID 797
ls MANUEL* MAINTENANCE* DONNEES* GUIDE* 2>&1   # aucun fichier
git -C /Users/bf/orca/workspaces/process-assistant/seabiscuit status --short | head  # 4 fichiers non suivis
```

**Écart.** Pas de page de maintenance/relève contextualisée ; services nouveaux non documentés sur `main` ;
espace de travail non propre (fichiers non suivis) ; preuves de doc non fiables (docs_pa FAIL).

**Action.** Après les fusions, écrire un `MAINTENANCE.md` court en une ligne par changement courant (changer un
modèle, un seuil, une source, la sauvegarde, le pont n8n, le lien Colab, redémarrer/arrêter les services, restaurer
DVC), avec commande de contrôle. Ajouter une section relève (qui possède, journaux, décisions en attente).
Ne pas recopier les guides complets d'airbag (GUIDE/MIGRATION/DONNEES) : PA a déjà README/REJOUER/docs, une page
courte suffit. Intégrer les fichiers non suivis de seabiscuit ou les écarter explicitement (sans suppression ici).

**Verdict.** Automatisation launchd/livraison : déjà là. Tableau de maintenance et relève : à faire (gain :
reprise par un autre ; coût : faible ; risque : faible). Guides longs dupliqués : à ne pas faire ici (entretien >
valeur).

**Critère PASS / FAIL.** Actuel : FAIL (pas de tableau de maintenance/relève sur `main`). Phase 2 PASS si
`MAINTENANCE.md` couvre au moins 7 changements avec commande de contrôle, liste les services et journaux, et que
les contrôles docs passent ; FAIL sinon.

**Priorité.** P2.

---

## Couche 16 — Angles morts et analyse critique

**Exigence (contexte de ce projet).** Les angles morts sont nommés et suivis par un signal ou un test ; un relecteur
distinct peut contredire les chiffres ; aucune affirmation sans commande rejouée.

**État mesuré.** La critique externe a déjà été pratiquée : audit précédent avec autocritique, revues Codex
contradictoires dans seabiscuit (`attestation_rev3.md` : verdict global FAIL sur la précision des latences et de
l'hypothèse disque USB, tout en validant les tests/docs/gitleaks d'alors), limites listées dans
`rapport-pratique.md`. Mais cette lecture même contredit plusieurs affirmations du rapport : `docs_pa --verif` est
FAIL aujourd'hui alors qu'il est annoncé PASS ; la branche est poussée sur `origin` alors que le rapport dit aucun
push ; la suite 86/86 n'a pas été rejouée ici ; les commits documentaires échappent à la CI. Angles morts
persistants : index potentiellement périmé (pas de synchro SharePoint), fichiers illisibles et journal invisibles,
pas d'essai de restauration, exécutions n8n non vérifiées par API (BLOQUÉ), permissions SharePoint absentes,
visibilité GitHub publique vs checklist privée, injection de document non testée, verdicts périmés, fichiers non
suivis, latences vidéo dépendantes d'un disque USB.

**Preuve.**
```bash
sed -n '1,15p' preuves/revue-codex/attestation_rev3.md   # verdict global FAIL, points 2 et 3
ls docs/angles-morts.md 2>&1   # absent
.venv/bin/python outils/docs_pa.py --verif | grep VERDICT   # FAIL (contredit le rapport)
git -C /Users/bf/orca/workspaces/process-assistant/seabiscuit branch -r --contains HEAD  # origin/... seulement
```

**Écart.** Pas de registre d'angles morts persistant avec signaux ; pas de contrôle systématique des affirmations
du rapport ; écarts de statut non corrigés.

**Action.** Écrire `docs/angles-morts.md` (MD + HTML) avec une ligne par angle mort, un signal au cockpit (couche 5)
et un test ou la mention explicite « non couvert », plus une section « ce que le panneau ne peut pas voir ».
Confier la phase 2 à un vérificateur Codex distinct (section suivante). Refuser tout rapport sans commande rejouée
et tout chiffre recopié sans date.

**Verdict.** Critique externe et contradictions : déjà pratiquées. Registre + signaux + vérificateur distinct :
à faire (gain : fiabilité ; coût : faible ; risque : faible).

**Critère PASS / FAIL.** Actuel : FAIL (registre absent, contradictions non soldées). Phase 2 PASS si
`docs/angles-morts.md/.html` existe, chaque ligne a un signal/test, et le vérificateur Codex distinct signe un
verdict avec commandes rejouées ; FAIL sinon.

**Priorité.** P1.

---

## Les cinq actions les plus utiles (dans l'ordre)

### Action 1 — Remettre la vérification documentaire, la CI et les garde-fous au vert

Couvre les couches 1, 2, 9, 11, 14 et prépare les autres.

1. Régénérer les docs pour que `docs_pa.py --verif` passe sur `main` (`CLAUDE.md` dans la carte) et, après fusion,
   sur les nouveaux fichiers (`outils/launchd/...` ou ne pas les fusionner).
2. Corriger les renvois : `00-DIRECTION/plan.md` créé ou `AGENTS.md` corrigé ; `REJOUER.html` généré ou lien
   `README.html` corrigé ; phase 4/5 documentées par le vérificateur (ne pas réécrire un verdict soi-même).
3. Retirer `**.md`/`**.html`/`docs/**` de `paths-ignore` (ou déclencher au moins un job docs) et vérifier qu'un
   commit documentaire déclenche la CI.
4. Ajouter les SHA-256 des téléchargements uv et gitleaks dans `.forgejo/workflows/ci.yml`.
5. Ajouter `.env*` au `.gitignore`, un court `DONNEES.md` (Loi 25, corpus fictif, pas de données réelles dans
   Drive/Colab/cloud, visibilité GitHub à trancher par le propriétaire), et un contrôle CI `git ls-files` refusant
   `data/`, `dossiers.yaml`, `.env*`.

**Commandes de contrôle (phase 2, à rejouer par le vérificateur).**
`outils/verifier_docs.py`, `outils/docs_pa.py --verif` (doivent rendre PASS), contrôle des liens internes (0 cassé),
`gitleaks detect --no-git --source . --redact --no-banner --config outils/gitleaks.toml` (0 fuite), un commit
documentaire de test déclenche la CI et la CI passe.

**Critère PASS.** Tous les contrôles ci-dessus sortent en code 0, la carte inclut tous les fichiers suivis, aucun
lien interne cassé, aucun secret/donnée suivi. **Retour arrière.** `git revert` du commit ; les fichiers régénérés
sont reproductibles par `docs_pa.py` et les sauvegardes `.backups/` restent disponibles. En cas d'échec de la CI,
ne pas fusionner.

### Action 2 — Intégrer dans `main` le pont n8n réel de seabiscuit

Couvre la couche 7. Reprendre de la branche `rag/n8n_bridge.py`, les routes JSON de `rag/cockpit.py`,
`integrations/n8n/pa-bridge-workflow.json`, `tests/test_n8n_bridge.py`, les fiches docs correspondantes.
`PA_N8N_WEBHOOK` reste vide par défaut ; n8n reste un appel sortant non bloquant.

**Critère PASS.** Sur `main` : `tests/test_n8n_bridge.py` et les tests ciblés passent ; le JSON du workflow a
4 nœuds paramétrés et connectés (0 nœud vide) ; avec n8n allumé un appel `/api/v1/ask` renvoie un `execution_id`
(si l'instance est disponible) ; avec `PA_N8N_WEBHOOK` vide ou n8n éteint, PA répond quand même et note
`n8n.ok=false` ; gitleaks rend 0. **Retour arrière.** Retirer `PA_N8N_WEBHOOK` de l'environnement et/ou
`git revert` du commit ; le workflow n8n peut être laissé inactif ou restauré depuis l'export avant (SHA-256
conservé dans `preuves/n8n/`).

### Action 3 — Intégrer DVC dans `main` et prouver la restauration

Couvre les couches 10 et 13. Reprendre `data.dvc`, `.dvc/config`, `.dvcignore` de seabiscuit (remote VPS interne
via Tailscale, aucune nouvelle clé), puis ajouter un essai de restauration dans un dossier temporaire et sa
documentation.

**Critère PASS.** `dvc status` propre ; `dvc pull` dans un dossier temporaire rend les 2 fichiers de `data/` avec
les mêmes SHA-256 ; `dvc status -c` en phase si le remote est joignable ; aucun document réel dans le remote ;
gitleaks rend 0. **Retour arrière.** Supprimer `.dvc/`, `data.dvc`, `.dvcignore` du commit (les données `data/`
restent intactes) et remettre le remote local si besoin ; le dépôt DVC distant ne bloque pas PA.

### Action 4 — Rendre le carnet Colab accessible par Google Drive

Couvre la couche 14. En phase 2 seulement, déposer `notebooks/colab-rag-drive.ipynb` (7 082 octets, < 569 Ko)
avec `orca drive upload`, puis remplacer le lien `github.com/.../main/notebooks/colab-rag-drive.ipynb` par
`https://colab.research.google.com/drive/<id>` dans le carnet et les docs, et documenter la mise à jour du carnet
par « Gérer les versions / Importer une nouvelle version » pour garder le lien. Ne déposer que du contenu fictif.

**Critère PASS.** Fichier déposé < 569 Ko, ID/lien Drive noté, lien ouvrable par le compte propriétaire, exécution
locale du carnet toujours PASS, docs et liens internes à jour, aucun secret dans le carnet. **Retour arrière.**
Remettre l'ancien lien dans le carnet/docs et retirer le fichier Drive (ou le renommer) ; le fichier d'origine
reste dans le dépôt.

### Action 5 — Rendre visibles les angles morts et la relève

Couvre les couches 5, 15 et 16. Ajouter au cockpit une carte « Santé des données » et une page
`docs/angles-morts.md/.html` ; ajouter `MAINTENANCE.md` (tableau changement → fichier → régénérer → contrôler,
services, journaux, relève).

**Critère PASS.** La carte affiche et teste : fraîcheur/nombre de fichiers et passages, fichiers illisibles,
erreurs du journal, présence/âge de la sauvegarde DVC, configuration n8n, état des modèles, état docs ; chaque
angle mort a un signal/test ou la mention « non couvert » ; le tableau de maintenance couvre au moins 7 changements
courants ; `verifier_docs.py` et `docs_pa.py --verif` passent. **Retour arrière.** `git revert` du commit UI/doc ;
le cockpit et les docs précédents restent fonctionnels, les signaux ajoutés sont en lecture seule.

---

## Ce qui est refusé ici, et pourquoi

- **Copier le contenu du PoC airbag ou du cahier des charges d'un tiers.** Refusé : seules les méthodes sont
  reprises ; le corpus et les textes restent Maplewood/fictifs.
- **Copier le module `reglages/` générique et son serveur MCP tels quels.** Refusé pour PA : le module lit/écrit
  seulement du JSON (`catalogue.json`), PA utilise YAML ; le cockpit couvre déjà la bascule des modèles avec
  sauvegarde et journal ; une adaptation créerait une seconde voie d'écriture à maintenir. On garde le cockpit et on
  ajoute seulement manuel + validation de `config.yaml`.
- **Repli automatique du modèle de réponse/embeddings vers un second grand modèle local.** Refusé : masque les
  pannes, charge un modèle lourd sans mesure et ne répond à aucun besoin démontré ; le repli sûr existe déjà pour
  reranker/vision. On ajoute un test de panne.
- **Migrer vers RAGFlow ou refaire la comparaison.** Déjà mesuré et rejeté dans seabiscuit (qualité 8/10 contre
  10/10, environ 15 fois plus lent, 4,3 Gio de RAM contre 351 Mio) ; ne pas rouvrir.
- **Importer `stockage.py` multi-fournisseurs (Drive/OneDrive/git bundle).** Refusé : 144 Ko reconstructibles,
  remote VPS interne déjà prévu ; un second mécanisme de sauvegarde ajouterait plus d'entretien que de valeur.
- **Créer maintenant un gabarit multi-sources `source_NOM.py`.** Refusé : une seule source existe (dossier local) ;
  attendre le vrai connecteur SharePoint.
- **Construire le pipeline complet versions/releases Forgejo.** Refusé pour l'instant : aucun consommateur de
  version gelée, aucun tag ; priorité au bon fonctionnement de la CI documentaire et des secrets. À revoir si un
  paquet immuable est demandé.
- **Implémenter F5, F6, F8, F10, F11, F12 maintenant.** Refusé dans cet apport : ce sont des fonctionnalités
  produit v1 (M365/SharePoint, approbation, export PDF, avis), hors des méthodes airbag ; les documenter comme non
  livrées suffit pour la phase 1/2.
- **Publier, pousser, déposer sur Drive ou fusionner en phase 1 ; lancer la phase 2 avant le feu vert de Cash-flow ;
  changer la visibilité GitHub ou toucher au coffre sans décision.** Refusé par les garde-fous de la tâche.

---

## Vérificateur prévu pour la phase 2

Le vérificateur est **Codex**, distinct de l'exécutant (et distinct du présent auteur du plan). Il ne valide pas
son propre travail et ne partage pas la session de l'exécutant. Son mandat : rejouer chaque critère PASS des cinq
actions sur les fichiers réels, avec codes de retour, et vérifier les affirmations du rapport (y compris celles
qui se sont révélées fausses ici : `docs_pa --verif`, état de la branche, fraîcheur des preuves). Il signe
`agent-sign.py start/end --role verificateur` et dépose son verdict dans `00-DIRECTION/phase-2-verdict.md`.
Il exige au minimum : `verifier_docs.py` et `docs_pa --verif` PASS, tests ciblés + suite complète (ou rapport
daté), gitleaks 0, restauration DVC identique, contrôle du workflow n8n sans nœud vide, lien Colab Drive testé,
et absence de secret/donnée réelle. Il relève toute contradiction sans la masquer. Aucun PASS sans commande
rejouée. La phase 2 n'est pas autorisée avant le feu vert explicite de Cash-flow.

---

## Limites de cet audit et ce qui rendrait ce plan faux

- Non rejoué ici pour rester en lecture seule et léger : la session Colab réelle, l'exécution locale complète du
  carnet, le rejeu réseau DVC (`dvc status -c`), le roundtrip n8n réel, la suite complète 86/86, l'installation
  fraîche `install.sh` (téléchargements lourds interdits). Ces points s'appuient sur des preuves enregistrées, dont
  certaines sont datées du 2026-12-10, 2026-12-17 ou 2026-12-21.
- Deux fragilités principales : (1) l'état des services et des branches peut changer entre cette lecture et la
  phase 2 (par exemple une correction de docs ou un merge intermédiaire) ; (2) les preuves non rejouées
  (Colab, DVC distant, n8n réel, 86/86) peuvent être plus anciennes ou moins complètes que ce qu'elles annoncent,
  comme l'a montré l'écart sur `docs_pa --verif`. Si l'un de ces points est faux, les actions 2, 3 ou 4 doivent
  être rejouées avant validation.

## Résumé (12 lignes exactement)

C1 FAIL (matrice F1-F12 et renvois a faire) ; C2 FAIL (Loi 25, .env non ignore, public/private) ; C3 PASS (coeur separe, test de frontiere a faire) ; C4 PASS (dossiers remplacables, SharePoint differe).
C5 FAIL (sante des donnees et angles morts invisibles) ; C6 FAIL (manuels et validation config absents) ; C7 FAIL sur main / PASS sur branche (pont n8n prouve) ; C8 PASS (4 roles locaux mesures, repli reranker/vision).
C9 PASS gitleaks 0 avec reserve .env/public ; C10 FAIL (panne modele principal et restauration non testees) ; C11 FAIL (docs_pa rouge, commits docs sautent la CI, sans SHA256) ; C12 FAIL (chemins /Users/bf en dur, preuve de clone ancienne).
C13 FAIL sur main / PASS partiel branche (DVC sans restauration) ; C14 FAIL (lien Colab 404, docs rouges, 1 lien casse) ; C15 FAIL (pas de maintenance/releve sur main) ; C16 FAIL (pas de registre d'angles morts, ecarts non soldes).
Action 1 : remettre docs, liens, CI (docs inclus), SHA256, .env* et note Loi 25 au vert ; PASS = controles docs/liens/gitleaks/CI verts ; retour arriere git revert.
Action 2 : integrer le pont n8n de seabiscuit dans main, PA_N8N_WEBHOOK vide par defaut ; PASS = tests n8n, 0 noeud vide, PA repond n8n eteint ; retour arriere revert ou variable vide.
Action 3 : integrer DVC dans main et prouver la restauration en dossier temporaire ; PASS = dvc status propre et 2 fichiers identiques SHA-256 ; retour arriere retirer .dvc/data.dvc.
Action 4 : deposer le carnet Colab (7082 octets, moins de 569 Ko) dans Drive via orca drive upload et pointer colab.research.google.com/drive/<id> ; PASS = lien ouvrable et docs a jour ; retour arriere ancien lien.
Action 5 : carte sante au cockpit + docs/angles-morts.md/.html + MAINTENANCE.md ; PASS = signaux testes, registre complet, docs vertes ; retour arriere git revert.
Refus 1 : copier le contenu du PoC tiers ou du cahier des charges ; seules les methodes sont reprises, corpus fictif conserve.
Refus 2 : module reglages generique + MCP tels quels (JSON vs YAML, doublon cockpit) et repli automatique du grand modele (masque les pannes).
Refus 3 : migration RAGFlow deja rejetee, stockage multi-fournisseurs redondant, gabarit multi-sources premature, pipeline release complet, F5/F6/F8/F10-F12 hors apport, toute publication/push/phase 2 avant feu vert Cash-flow.
