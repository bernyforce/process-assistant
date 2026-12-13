# Phase 3 : Plans sourcés et mesure

**But.** Mesurer sur le jeu d'or : fidélité, citations exactes, refus, clarification, version.

## Commandes

- `.venv/bin/python outils/evaluer.py --jeu preuves/phase-0/jeu-or.csv --sortie preuves/phase-3`
- `./rejouer.sh 3`.

## Code déterminant

### `outils/evaluer.py:40-46` (citation_exacte)

Une citation n'est exacte que si le fichier ET la page sont les bons.

```python
def citation_exacte(sources, fichier_or, page_or):
    """Vrai si une des sources citées a le bon fichier ET la bonne page du jeu d'or.
    Le bon fichier seul ne suffit pas : l'utilisateur doit pouvoir ouvrir la page exacte."""
    for s in sources:
        if fichier_or.replace("\\", "/").endswith(s["fichier"]) and str(s["page"]) == str(page_or):
            return True
    return False
```

### `outils/evaluer.py:28-37` (juger)

Un juge local (Qwen4-35B) répond OUI ou NON : la réponse contient-elle l'information attendue sans rien inventer ?

```python
def juger(question, attendue, reponse, passages):
    texte = (f"Question : {question}\nInformation attendue : {attendue}\n\nPassages cités :\n" + "\n---\n".join(passages)
             + f"\n\nRéponse générée : {reponse}\n\n{QUESTION_JUGE}")
    corps = {"model": JUGE_MODELE, "temperature": 0, "max_tokens": 5,
             "chat_template_kwargs": {"enable_thinking": False},
             "messages": [{"role": "user", "content": texte}]}
    req = urllib.request.Request(JUGE_URL, data=json.dumps(corps).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        sortie = json.loads(r.read())["choices"][0]["message"]["content"].strip().upper()
    return sortie.startswith("OUI")
```

## Captures réelles

- [cmd-ask-plan-odoo](../../preuves/captures/cmd-ask-plan-odoo.png)
- [cmd-ask-plan-nks](../../preuves/captures/cmd-ask-plan-nks.png)
- [cmd-ask-fr](../../preuves/captures/cmd-ask-fr.png)
- [cmd-clarification](../../preuves/captures/cmd-clarification.png)
- [cmd-refus](../../preuves/captures/cmd-refus.png)
- [cmd-metriques](../../preuves/captures/cmd-metriques.png)

Mandat, rapport et verdict : `00-DIRECTION/phase-3-task.md`, `phase-3-report.md`, `phase-3-verdict.md`.

[Retour à l'index](../index.md)
