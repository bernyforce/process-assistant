# Phase 1 : Module plan et tests

**But.** Ajouter au RAG de référence le plan numéroté, la version par date et la clarification, avec des tests.

## Commandes

- `.venv/bin/python -m unittest discover -s tests` : OK.
- `./rejouer.sh 1`.

## Code déterminant

### `rag/plan.py:59-69` (filtrer_version)

Un document n'est gardé que s'il est en vigueur au jour demandé. C'est ce qui fait passer de Odoo à NKS sans bascule manuelle.

```python
def filtrer_version(resultats, jour, lire=entete_fichier):
    """Retire les passages des documents qui ne sont pas en vigueur au jour demandé ; ajoute r['systeme'].
    Pourquoi : une procédure Odoo et une procédure NKS disent des choses opposées ; seule la date tranche.
    `lire` est injectable pour tester sans index (les tests passent une fonction qui rend un en-tête fixe)."""
    garde = []
    for r in resultats:
        e = lire(r["collection"], r["relatif"])
        if en_vigueur(e, jour):
            r = dict(r, systeme=(e or {}).get("systeme", ""))
            garde.append(r)
    return garde
```

### `rag/plan.py:78-99` (clarification)

Si la ligne la plus proche de la question dit « Varies by province » et que la province n'est pas donnée, l'assistant pose une question au lieu de deviner.

```python
def clarification(question, resultats, n=3):
    """Rend une question de précision si la réponse dépend de la province et que la question ne la donne pas.
    Étapes : 1) la question cite déjà une province : rien à demander ; 2) on cherche les lignes marquées
    « varies by province » dans les meilleurs passages ; 3) on ne demande que si une de ces lignes est
    parmi les plus proches de la question (mots en commun), pour ne pas déranger l'utilisateur à tort."""
    q = " " + question.lower() + " "
    if any(p in q for p in PROVINCES):
        return None
    if not resultats:
        return None
    lignes = [l for r in resultats[:n] for l in re.split(r"\n|(?=\b(?:Step|Étape) \d)", r["texte"]) if l.strip()]
    marquees = [l for l in lignes if any(m in l.lower() for m in MARQUE_PROVINCE)]
    if not marquees:
        return None
    mots = _racines(question)
    score = {l: len(mots & _racines(l)) for l in lignes}
    meilleur = max(score.values())
    if meilleur > 0 and any(score[l] >= meilleur for l in marquees):
        if langue(question) == "fr":
            return "Dans quelle province se trouve votre site : Québec ou Ontario ? La procédure change selon la province."
        return "Which province is your site in: Quebec or Ontario? The procedure depends on the province."
    return None
```

### `rag/plan.py:106-139` (construire)

Le modèle reçoit des passages numérotés et doit finir chaque étape par [n]. Le code relie [n] au fichier et à la page.

```python
def construire(question, resultats, reglages, jour):
    """Plan numéroté à partir des passages déjà filtrés. Chaque étape finit par [n].
    Ordre des décisions : refus si rien n'est assez proche (seuil_refus), sinon clarification si la
    province manque, sinon appel du modèle de réponse. Le code (pas le modèle) relie chaque [n] au
    fichier et à la page : la source citée ne peut donc pas être inventée."""
    if not resultats or max(r["cosinus"] for r in resultats) < reglages["seuil_refus"]:
        return _refus()
    clar = clarification(question, resultats)
    if clar:
        return valider("reponse", {"texte": clar, "refus": False, "clarification": True, "etapes": [],
                                   "sources": [{"n": 1, "fichier": resultats[0]["relatif"], "page": resultats[0]["page"],
                                                "collection": resultats[0]["collection"]}]})
    contexte = "\n\n".join(f"[{i}] ({r['relatif']}, page {r['page']}) {r['texte']}" for i, r in enumerate(resultats, start=1))
    lg = "français" if langue(question) == "fr" else "English"
    systeme = (f"Tu es un assistant de procédures internes. Réponds en {lg}. Utilise seulement les passages fournis. "
               "Rends TOUJOURS un plan numéroté (1., 2., 3., ...), une étape par ligne, même si une seule étape suffit ; garde les rôles, formulaires et approbations. "
               "Termine chaque étape par la référence [n] du passage qui la justifie. N'invente rien. "
               f"Si les passages ne couvrent pas la demande, écris exactement : {REFUS}")
    msgs = [{"role": "system", "content": systeme},
            {"role": "user", "content": f"Date du jour : {jour}\n\nPassages :\n{contexte}\n\nObjectif : {question}"}]
    opts = {"temperature": 0}
    if client.bloc("reponse").get("fournisseur") == "local":
        opts["chat_template_kwargs"] = {"enable_thinking": False}
    texte = client.chat("reponse", msgs, **opts).strip()
    if REFUS in texte:
        return _refus()
    etapes = [l.strip() for l in texte.splitlines() if re.match(r"^\s*\d+[.)]\s", l)]
    cites = sorted({int(n) for n in re.findall(r"\[(\d+)\]", texte) if 1 <= int(n) <= len(resultats)})
    sources = [{"n": n, "fichier": resultats[n - 1]["relatif"], "page": resultats[n - 1]["page"],
                "collection": resultats[n - 1]["collection"], "systeme": resultats[n - 1].get("systeme", "")}
               for n in (cites or [1])]
    passages = [resultats[s["n"] - 1]["texte"] for s in sources]
    return valider("reponse", {"texte": texte, "refus": False, "clarification": False, "etapes": etapes, "sources": sources,
                               "passages": passages})
```

## Captures réelles

- [cmd-tests](../../preuves/captures/cmd-tests.png)

## Fichiers ajoutés

- `rag/plan.py` : plan numéroté, version par date, clarification, refus.
- `rag/contrats.py` : validation des contrats JSON.
- `rag/__init__.py` : paquet rag.
- `notebooks/phase-1.ipynb` : carnet qui rejoue la phase 1.

## Chaîne d'appel

`rag/cli.py` `cmd_ask` appelle `plan.planifier`, qui appelle `recherche`, `filtrer_version`, `clarification`, puis `construire` et `client`.

## Preuve

`.venv/bin/python -m unittest discover -s tests` ; contrôle rejouable : `./rejouer.sh 1`.

## Changements

- 2026-12-14 : `plan.cite_province` détecte la province par mot entier, sans accent ni casse (Québec, quebec, QC, Ontario) et `ON` en majuscules seulement ; avant, « on » dans « depends on the role » passait pour l'Ontario et « in ON? » n'était pas reconnu.
- 2026-12-13 : commit `f34bbd6`, Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- 2026-12-10 : commit `f9454c6`, Process Assistant : code RAG, module plan, corpus fictif, jeu d'or, outils, carnet Colab
- 2026-12-13 : fiche complétée (fichiers, chaîne d'appel, preuve, changements), mandat `documentation-phases-task.md`.

Mandat, rapport et verdict : `00-DIRECTION/phase-1-task.md`, `phase-1-report.md`, `phase-1-verdict.md`.

[Retour à l'index](../index.md)
