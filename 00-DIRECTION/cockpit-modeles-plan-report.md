# Rapport : cockpit, rôle des modèles, plan du projet, sources pour apprendre

Exécutant : Claude Opus 5.5 (worker Orca), 2026-12-13. Mandat : `/Users/bf/projets/Process Assistant/00-DIRECTION/cockpit-modeles-plan-task.md`.
Je n'ai pas touché `00-DIRECTION/preflight-jupyterlab/` ni `preuves/rejeu-2026-12-13.json`. Aucun push.

## Ce qui est fait
- Nouveau module `rag/apercu.py` : fiches des modèles, page `/plan`, page `/apprendre`, API `/api/modeles`, code en lecture seule `/plan/code/<fichier>` (liste blanche).
- Onglet Modèles : les fiches s'affichent tout de suite ; le service, l'état « répond » et l'emplacement se chargent ensuite par HTMX, une fiche à la fois ; l'ancienne gestion (charger, basculer) se charge en dessous (`/fragment/gestion`).
- Tout est relu à chaque affichage : `modeles.yaml`, `docs/carte-des-fichiers.md`, la liste des sources, `preuves/apprendre/json/liens.json`.
- Navigation : liens Modèles, Plan du projet et Pour aller plus loin dans le cockpit, dans `/visite` et sur les nouvelles pages ; `/?onglet=modeles` ouvre l'onglet Modèles.
- `outils/controle_liens.py` : contrôle des liens sans suivre les redirections, résultat dans `preuves/apprendre/json/liens.json`.
- Tableaux du cockpit : `table-layout:fixed` et coupure des mots longs, pour tenir à 375 px.
- Doc régénérée (`outils/docs_pa.py`) ; rôles ajoutés dans la carte pour `rag/apercu.py` et `outils/controle_liens.py`.

## Emplacement de chaque modèle
Preuves brutes : `preuves/modeles/emplacements.log` (commandes manuelles) et `preuves/apprendre/log/api-modeles.log` (même résultat par `/api/modeles`).

| Rôle | Modèle | Service | Emplacement | Taille | Commande qui l'a trouvé |
|---|---|---|---|---|---|
| reponse | gemma-4-26B-A4B-heretic-Q4_K_M | llama-server routeur, port 8000 | `/Users/bf/ai-stack/models/gemma4-heretic/gemma-4-26B-A4B-it-uncensored-heretic-Q4_K_M.gguf` | 16,80 Go | `curl -s 127.0.0.1:8000/v1/models` (champ `status.args`, option `--model`) |
| embeddings | bge-m3 | Ollama, port 11434 | `/Users/bf/.ollama/models/blobs/sha256-daec91ff…062c` | 1,16 Go | `ollama show --modelfile bge-m3` (ligne FROM) ; le cockpit lit la même ligne par `POST /api/show` |
| vision (actif: false) | qwen2.5vl-3b-cpu | Ollama, port 11434 | `/Users/bf/.ollama/models/blobs/sha256-e9758e58…db4d` | 3,20 Go | `ollama show --modelfile qwen2.5vl-3b-cpu` (ligne FROM) |
| reranker (actif: false) | bge-reranker-v2-m3 | llama-server simple, port 8092 | `/Users/bf/ai-stack/models/rerank/bge-reranker-v2-m3-Q8_0.gguf` | 0,64 Go | `curl -s 127.0.0.1:8092/v1/models` (champ `model`) |

Si aucune de ces sources ne donne de chemin, la fiche affiche « emplacement non trouvé ».

## Contrôles
- Tests : `.venv/bin/python -m unittest discover -s tests` donne 73 tests OK, code 0 (`preuves/apprendre/log/tests.log`), dont 10 nouveaux dans `tests/test_apercu.py`.
- curl : 200 sur `/`, `/plan`, `/apprendre`, `/api/modeles`, `/?onglet=modeles`, `/visite` (`preuves/apprendre/log/curl.log`).
- Liens : 15 sur 15 en 200 ou 308, code 0 (`preuves/apprendre/json/liens.json`).
- Captures : `preuves/visite/png/{plan,apprendre,modeles}-{1280,375}.png`, largeur de page égale à la fenêtre, donc sans défilement horizontal (`preuves/apprendre/log/captures.log`).
- `outils/docs_pa.py --verif` : seul FAIL restant, « carte complète », à cause des fichiers non suivis de `00-DIRECTION/preflight-jupyterlab/` (autre travail, je ne les ai pas mis dans la carte).
- J'ai relancé le service `com.bernard.process-assistant` (`launchctl kickstart -k`) pour qu'il serve le nouveau code.

## Questions de la visite et commandes Essayer qui diffèrent
| Carte | Question du cockpit | Commande de la vidéo | Proposition |
|---|---|---|---|
| 02 | durée de l'orientation sécurité | `search "remboursement client"` | Question : « Comment rembourser un client ? » |
| 03 | welcome email | `ask "Comment accueillir un employé saisonnier ?"` | Question : « Comment accueillir un employé saisonnier ? » |
| 04 | vacation policy (identique) | idem + tax forms | Rien à changer |
| 05 | close the cash register, date 2026-12-10 | mêmes mots, dates 2026-11-01 et 2027-04-15 | Garder la question, date 2027-04-15 comme la vidéo |
| 01, 06, 07, P4, P6 | question d'onboarding ou de caisse | commandes sans question (connect, serve, rejouer, verif, tests) | Pas de conflit : la question sert seulement le cockpit |

Je n'ai rien changé : ni les commandes des vidéos ni les questions. Le choix revient au vérificateur.

## Points fragiles
- L'emplacement dépend de ce que le service expose : un modèle routeur lancé par `--hf-repo` n'a pas de `--model`, il serait « non trouvé ».
- La liste des sources vit hors du dépôt (`RAG_SOURCES`) ; sur un clone neuf, `/apprendre` affiche « Aucune source vérifiée trouvée ».
