# Phase 3b : Cockpit et page des modèles

**But.** Poser une question dans une page web et voir ou changer les modèles.

## Commandes

- `./rag.sh serve` puis http://127.0.0.1:8765
- `./rejouer.sh 3b`.

## Code déterminant

### `rag/cockpit.py:176-204` (basculer)

Changer de modèle = réécrire la ligne `modele:` d'un bloc de modeles.yaml, après sauvegarde, avec trace dans le journal.

```python
def basculer(role, modele, qui="cockpit"):
    """Change `modele:` du bloc du rôle dans modeles.yaml (commentaires conservés), sauvegarde horodatée avant."""
    modele = modele.strip()
    if not re.fullmatch(r"[\w./:@+-]+", modele):
        raise ValueError("nom de modèle invalide")
    f = config.fichier_modeles()
    if role not in config.modeles():
        raise KeyError(f"rôle inconnu : {role}")
    rep = f.parent / ".backups"
    rep.mkdir(exist_ok=True)
    sauve = rep / f"{f.name}.bak-{datetime.datetime.now():%Y%m%d-%H%M%S-%f}"
    shutil.copy2(f, sauve)
    if sauve.read_bytes() != f.read_bytes():
        raise RuntimeError("sauvegarde non conforme, modification annulée")
    lignes, dans = f.read_text(encoding="utf-8").splitlines(keepends=True), False
    for i, l in enumerate(lignes):
        if re.match(r"^\S.*:\s*$", l):
            dans = l.split(":")[0] == role
        elif dans and re.match(r"^\s+modele:", l):
            lignes[i] = re.sub(r"modele:.*", f"modele: {modele}", l.rstrip("\n")) + "\n"
            break
    else:
        raise RuntimeError("ligne modele introuvable")
    f.write_text("".join(lignes), encoding="utf-8")
    if config.modeles()[role]["modele"] != modele:
        shutil.copy2(sauve, f)
        raise RuntimeError("écriture non conforme, original restauré")
    journaliser_modele(role, modele, "bascule", qui)
    return str(sauve)
```

### `rag/cockpit.py:248-263` (fragment_question)

L'onglet Question appelle le module plan et affiche le plan avec ses sources.

```python
def fragment_question(q=""):
    corps = ""
    if q:
        try:
            reg = config.reglages()
            rep = plan.planifier(q, reg)
            src = "".join(f"<li>[{s['n']}] {source.lien(s['fichier'], s['page'])}</li>" for s in rep["sources"])
            corps = f"<div class='card'><h2>Plan ({html.escape(rep['date'])})</h2><p style='white-space:pre-line'>{html.escape(rep['texte'])}</p><h3>Sources</h3><ul>{src or '<li>aucune</li>'}</ul></div>"
            if rep.get("clarification"):  # un clic repose la même question avec la province ajoutée
                corps += "<div class='card'>" + " ".join(
                    f"<button hx-get='/fragment/question?q={urllib.parse.quote(q + ' (' + pr + ')')}' hx-target='#contenu'>{pr}</button>"
                    for pr in ("Québec", "Ontario")) + "</div>"
        except Exception as e:
            corps = f"<div class='card'><b>Erreur :</b> {html.escape(str(e))}</div>"
    return (f"<form hx-get='/fragment/question' hx-target='#contenu'><input name='q' value=\"{html.escape(q, quote=True)}\" "
            f"style='width:75%' autofocus placeholder='Votre question'> <button>Demander</button></form>{corps}")
```

## Captures réelles

- [cockpit-question](../../preuves/captures/cockpit-question.png)
- [cockpit-modeles](../../preuves/captures/cockpit-modeles.png)
- [cockpit-telephone-360](../../preuves/captures/cockpit-telephone-360.png)
- [cmd-modele-une-ligne](../../preuves/captures/cmd-modele-une-ligne.png)

## Fichiers ajoutés

- `rag/cockpit.py` : serveur web du cockpit (question, modèles, routes).
- `rag/n8n_bridge.py` : pont sortant vers n8n (webhook `PA_N8N_WEBHOOK`, vide par défaut = aucun appel) ; routes `GET /api/v1/health` et `POST /api/v1/ask` dans `rag/cockpit.py`.
- `rag/interface.py` : alias vers le cockpit.
- `rag/source.py` : sources cliquables : GET /source, POST /source/ouvrir (commit 6c45d6b).
- `rag/apercu.py` : fiches des modèles (/api/modeles), pages /plan et /apprendre (commit 85d7a5f).
- `outils/controle_liens.py` : contrôle les liens de /apprendre (commit 85d7a5f).
- `notebooks/phase-3b.ipynb` : carnet qui rejoue la phase 3b.

## Chaîne d'appel

`./rag.sh serve` appelle `cmd_serve`, puis `cockpit`. Le cockpit route vers `plan`, `apercu`, `source`, `visite` et `terminal`.

## Preuve

`tests/test_cockpit.py`, `tests/test_source.py`, `tests/test_apercu.py` ; contrôle rejouable : `./rejouer.sh 3b`.

## Changements

- 2026-12-24 : ajout du pont n8n sortant `rag/n8n_bridge.py` (désactivé sans `PA_N8N_WEBHOOK`) et des routes JSON `/api/v1/health` et `/api/v1/ask`, sans LaunchAgent ni LibreChat.
- 2026-12-14 : la clarification de province affiche deux boutons « Québec » et « Ontario » qui reposent la même question avec la province (htmx, même route /fragment/question).
- 2026-12-13 : /visite montre une section « Vidéos des phases » (0 à 6 avec 3b, puis la complète) ; les cartes 03, 06, P4, P6 et la carte complète lisent la démo de leur phase, avec un lien « ancienne version » (mandat `visite-videos-phases-task.md`).
- 2026-12-13 : commit `85d7a5f`, Cockpit : fiches des modèles (rôle, flux, service, emplacement sur disque), pages /plan et /apprendre, contrôle des liens
- 2026-12-13 : commit `a240d1d`, Visite : terminal intégré ttyd (127.0.0.1:7681) sous chaque carte, commande relue dans COMMANDES ; Terminal.app en lien discret
- 2026-12-13 : commit `6c45d6b`, Cockpit : sources cliquables (GET /source restreint aux dossiers connectés, POST /source/ouvrir pour les Word)
- 2026-12-13 : commit `f34bbd6`, Notebooks par phase (0 à 6 avec 3b) et complet réaligné, générés par fabriquer_carnet.py ; docstrings ; liens Notebook dans /visite
- 2026-12-13 : commit `0804c3e`, Thèmes : liste déroulante unique à la place des 5 boutons
- 2026-12-13 : commit `1439227`, Visite guidée /visite : cartes, vidéos en lecture seule, liste blanche des tests, carte des fichiers complétée
- 2026-12-10 : commit `f9454c6`, Process Assistant : code RAG, module plan, corpus fictif, jeu d'or, outils, carnet Colab
- 2026-12-13 : fiche complétée (fichiers, chaîne d'appel, preuve, changements), mandat `documentation-phases-task.md`.

Mandat, rapport et verdict : `00-DIRECTION/phase-3b-task.md`, `phase-3b-report.md`, `phase-3b-verdict.md`.

[Retour à l'index](../index.md)
