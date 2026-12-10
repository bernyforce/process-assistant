# Modules du RAG local

Chaque module échange des dictionnaires validés par `contrats/contrats.json` (fonction `contrats.valider(nom, objet)`, `ValueError` si non conforme). Lanceur : `./rag.sh <commande>` (le nom `rag` est pris par ce paquet).

| Module | Rôle | Entrée | Sortie (contrat) |
|---|---|---|---|
| `config.py` | Lit `config.yaml`, `modeles.yaml`, `dossiers.yaml` ; journal `data/journal.jsonl` | variables `RAG_RACINE`, `RAG_DATA`, `RAG_CONFIG`, `RAG_MODELES`, `RAG_DOSSIERS` | dictionnaires de réglages |
| `contrats.py` | Valide un objet selon un contrat | nom, objet | l'objet ou `ValueError` |
| `client.py` | Client unique compatible OpenAI ; 3 essais, attente 1 s puis 2 s | `chat(role, messages, **opts)`, `embeddings(role, textes)` | texte, liste de vecteurs |
| `ingestion.py` | Parcourt un dossier, calcule le SHA-256 | collection, dossier, réglages | `fichier` {collection, chemin, relatif, sha256, taille, statut} |
| `vision.py` | Tesseract, puis modèle de vision si `actif` | image, réglages | `vision` {texte, description, modele} |
| `extraction.py` | Fichier vers unités ; pages PDF sans texte rendues par `pdftoppm` puis vision | chemin, relatif, réglages | liste de `unite` {relatif, page, type, texte} |
| `decoupage.py` | Découpe (1200 caractères, chevauchement 200), en-tête `[relatif, page N]` | unités, réglages | liste de `passage` {id, relatif, page, type, texte} |
| `index.py` | Une base SQLite par collection : `fichiers`, `passages` (vecteur float32 normalisé), FTS5, `meta` (modèle et dimension) | fichier, passages, vecteurs | lignes SQLite |
| `recherche.py` | Cosinus top 30 + BM25 top 30, fusion RRF (k=60), toutes collections | question, réglages | liste de `resultat` (score RRF, cosinus) |
| `reponse.py` | Réponse citée `[n]`, ou refus `Non couvert par les documents indexés.` si cosinus max < `seuil_refus` | question, résultats | `reponse` {texte, refus, sources} |
| `cockpit.py` | Cockpit `127.0.0.1:8765` (`rag serve`) : onglet Question et onglet Modèles (état, mémoire, charger, décharger, redémarrer, bascule), 5 thèmes, HTMX local (`rag/static/htmx.min.js`) | question, `modeles.yaml` | réponse et sources ; `data/journal-modeles.jsonl` en ajout seul `{horodatage, role, modele, action, qui}` ; sauvegarde `.backups/` avant bascule |
| `interface.py` | Réexporte `servir` du cockpit | | |
| `cli.py` | `connect`, `disconnect`, `update [--full] [--collection X]`, `status`, `ask [--json]`, `search`, `serve`, `export`, `import [--remap A=B]` | arguments | JSON sur stdout, codes de sortie |

Codes de sortie : 0 succès, 1 erreur, 2 `update` refusé car le modèle ou la dimension d'embeddings a changé (relancer avec `--full`).

## Changer de modèle : une ligne

Dans `modeles.yaml`, modifier la ligne `modele:` du bloc voulu (et `base_url:` si le fournisseur change). Exemple : `modele: Qwen3.8-27B-UD-Q4_K_M` dans le bloc `reponse`. Pour un fournisseur distant, mettre le NOM de la variable d'environnement de la clé dans `cle_env`, jamais la clé.

## CPU seul

- llama-server : `llama-server -m <modele.gguf> --port 8000 -ngl 0`
- Ollama : option `num_gpu: 0` (Modelfile `PARAMETER num_gpu 0`, ou `"options": {"num_gpu": 0}` dans la requête).

## Démarrage CPU seul des modèles retenus (phase 3)
Tous sont forcés sur CPU. Ports : réponse 8000, embeddings Ollama 11434. Depuis le 2026-12-10, le rôle réponse est gemma-4-26B (choix de Bernard, `preuves/bascule-gemma/`), avec `top_k: 12` dans `config.yaml`.
```
# Réponse : gemma-4-26B-A4B-heretic-Q4_K_M, servi par le routeur llama-server du port 8000 (chargé à la demande)
# Ancien choix, gardé en repli : Qwen4-35B-A3B (le llama-server Homebrew ne charge pas Qwen4, on utilise le build qwen4)
/Users/bf/ai-stack/llama-qwen4/src/build/bin/llama-server -m <Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf> -ngl 0 --port 8104 --jinja -c 8192
# Embeddings : bge-m3 via Ollama (modèle léger, 1,2 Go)
ollama pull bge-m3
# Vision : qwen2.5vl:3b forcé CPU par un Modelfile (PARAMETER num_gpu 0)
printf 'FROM qwen2.5vl:3b\nPARAMETER num_gpu 0\n' > Modelfile && ollama create qwen2.5vl-3b-cpu -f Modelfile
```
Candidats de repli mesurés : Qwen3.8-4B (`llama-server -m Qwen3.8-4B-Q4_K_M.gguf -ngl 0 --port 8103 --jinja`) et Qwen3-Embedding-0.6B (`--embedding --pooling last -ngl 0`).
Évaluation : `python outils/evaluer.py --jeu preuves/phase-0/jeu-or.csv --sortie <dossier>` ; rappel : `python outils/rappel.py`.

## Problème : llama-server Homebrew et Qwen4
Le `llama-server` installé par Homebrew (`/opt/homebrew/bin/llama-server`) refuse de charger Qwen4-35B-A3B : son pré-tokeniseur « qwen4 » est inconnu de cette version. Preuve : `preuves/phase-3/srv-rep-35b-homebrew-echec.log`.
Contournement : utiliser le build local `/Users/bf/ai-stack/llama-qwen4/src/build/bin/llama-server` (voir docs/sources.md #17 pour la compilation `cmake -B build && cmake --build build --config Release`), lancé avec `-ngl 0 --jinja`. Le log du serveur qui fonctionne est `preuves/phase-3/srv-rep-35b.log`.
Reranker (phase 4) : bloc `reranker` de `modeles.yaml`, `actif: true` pour l'activer ; serveur `llama-server -m bge-reranker-v2-m3-Q8_0.gguf --reranking --port 8092`.

## Cockpit (phase 3b)
Ollama : charger et décharger par `keep_alive`. Routeur llama-server (port 8000) : `/models/unload` existe, `/models/load` n'existe pas (404 mesuré), le chargement se fait par une requête courte. Serveur simple (ports 8104, 8092) : boutons désactivés avec la raison. Événements « actif le » : `cockpit.actif_le("2026-12-10T12:00:00")` ou le champ de l'onglet Modèles. Tests : `python -m unittest tests.test_cockpit`.
