# Phase 3b : Cockpit et page des modèles

**But.** Poser une question dans une page web et voir ou changer les modèles.

## Commandes

- `./rag.sh serve` puis http://127.0.0.1:8765
- `./rejouer.sh 3b`.

## Code déterminant

### `rag/cockpit.py:175-203` (basculer)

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

### `rag/cockpit.py:243-254` (fragment_question)

L'onglet Question appelle le module plan et affiche le plan avec ses sources.

```python
def fragment_question(q=""):
    corps = ""
    if q:
        try:
            reg = config.reglages()
            rep = plan.planifier(q, reg)
            src = "".join(f"<li>[{s['n']}] {html.escape(s['fichier'])}, page {s['page']}</li>" for s in rep["sources"])
            corps = f"<div class='card'><h2>Plan ({html.escape(rep['date'])})</h2><p style='white-space:pre-line'>{html.escape(rep['texte'])}</p><h3>Sources</h3><ul>{src or '<li>aucune</li>'}</ul></div>"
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

Mandat, rapport et verdict : `00-DIRECTION/phase-3b-task.md`, `phase-3b-report.md`, `phase-3b-verdict.md`.

[Retour à l'index](../index.md)
