"""Génère les documents d'initialisation (MD + HTML 5 thèmes) des projets RAG de référence et Process Assistant.
Usage : python3 gen-init-docs.py <dossier_rag_initialisation> <racine_process_assistant>"""
import html, re, sys, pathlib

A = {
"document-cadre": ("Document cadre : RAG de référence", """
## But
Je construis un RAG local de référence qui répond aux questions sur un dossier de cours, avec la source exacte (fichier et page).

## Contexte
Le dépôt privé est github.com/bernyforce/rag-reference.
Le plan maître est `00-DIRECTION/plan.md` ; le lot d'explicabilité est cadré par `00-DIRECTION/explicabilite-task.md`.
Le corpus Aut. 2026 reste en lecture seule.

## Périmètre
- Inclus : ingestion par dossier, vision locale (OCR et description), index SQLite par dossier, recherche, réponse citée, interface, export et import.
- Inclus : documentation MD et HTML, carnet Colab, vidéo explicative.
- Exclu : envoi des données vers un service cloud, modification du corpus source.

## Parties prenantes
| Rôle | Qui |
|---|---|
| Propriétaire | Bernard Feugang Noussi |
| Planificateur-vérificateur | Claude Opus 5.5 |
| Exécutant | sous-agent distinct, mandaté par fichier |
| Vérificateur vidéo | Gemini 4 Néon (Antigravity) |

## Contraintes
- Tout tourne en local (modèles sur 127.0.0.1).
- Aucun secret dans le dépôt ; gitleaks propre avant chaque commit.
- Commits au seul nom de Bernard Feugang Noussi.

## Risques
| Risque | Parade |
|---|---|
| Modèle de vision trop lourd en CPU | comparer 2 candidats en phase 3, garder le plus petit qui passe |
| Citations inexactes | jeu d'or de 30 questions au moins, seuil 95 % |
| Mémoire saturée | mesure avant et après dans preuves/memoire-*.json |
"""),
"cahier-des-charges": ("Cahier des charges : RAG de référence", """
## Exigences fonctionnelles
| ID | Exigence | Métrique mesurable | Seuil |
|---|---|---|---|
| E1 | Branchement plug and play (`rag connect`, `disconnect`, `update`) | fichiers indexés = pris en charge moins illisibles | égalité exacte |
| E1b | Synchro par SHA-256 | fichiers retraités au 2e `update` sans changement | 0 |
| E2 | Vision locale sur images et pages PDF sans texte | pages lues avec citation fichier et page | 100 % des pages du jeu de test |
| E3 | Modules séparés reliés par `contrats/contrats.json` | tests de contrat | code retour 0 |
| E4 | Installation en une commande et migration | `./install.sh` puis `rag export` / `rag import` | index identique (SHA-256) |
| E5a | Fidélité des réponses | score sur le jeu d'or | ≥ 0,90 |
| E5b | Citations exactes | score sur le jeu d'or | ≥ 0,95 |
| E5c | Refus hors corpus | score sur questions pièges | ≥ 0,90 |
| E6 | Documentation et rejeu | `rejouer.sh` ; gitleaks | code 0 ; 0 fuite |
| E7 | Vidéo explicative | durée ; scènes ; sous-titres | 8 à 12 min ; 8/8 ; .srt aligné |

## Exigences d'explicabilité
| ID | Exigence | Métrique | Seuil |
|---|---|---|---|
| X1 | Carte des fichiers | fichiers git présents dans la carte | 100 % |
| X2 | Code déterminant par phase | extraits identiques octet pour octet | 100 %, au moins 1 par phase |
| X3 | Captures réelles | étapes décisives capturées dans preuves/captures/index.json | 100 % |
| X4 | Carnet Colab rejouable | exécution complète | sans erreur |

## Exigences non fonctionnelles
- Temps de réponse local mesuré et noté en phase 3.
- Aucune donnée personnelle ni index dans git.
"""),
"plan-jalons": ("Plan par jalons : RAG de référence", """
| Jalon | But | Critère binaire de sortie | Preuve |
|---|---|---|---|
| J0 | Cadrer : modèles, inventaire, jeu d'or ≥ 30 | inventaire = `find` ; jeu d'or validé | preuves/phase-0/ |
| J1 | Construire modules, CLI, tests | tests unitaires code 0 | preuves/phase-1/ |
| J2 | Plug and play sur un sous-ensemble réel | 2e update : traités = 0 | preuves/phase-2/ |
| J3 | Choisir les modèles légers en CPU | plus petit modèle qui passe les seuils | preuves/phase-3/ |
| J4 | Indexer Aut. 2026 et mesurer | fidélité ≥ 0,90 ; citations ≥ 0,95 ; refus ≥ 0,90 | preuves/phase-4/ |
| J5 | Rendre rejouable et documenter | rejouer.sh code 0 ; gitleaks 0 | preuves/phase-5/ |
| J6 | Vidéo explicative | 8 à 12 min, 8 scènes, .srt | preuves/phase-6/ |
| J7 | Rejeu à froid sur clone propre | même verdict | preuves/phase-7/ |
| J8 | Explicabilité (lot 8) | X1 à X4 au vert | preuves/captures/ |

Chaque jalon se ferme sur un PASS du vérificateur, rendu sur preuve machine.
"""),
"checklist-conformite": ("Checklist de conformité : RAG de référence", """
- [ ] Plan écrit et gelé dans 00-DIRECTION/ avant exécution.
- [ ] Exécutant distinct du vérificateur, mandat par fichier.
- [ ] Signature agent-ledger au début et à la fin de chaque intervention.
- [ ] Sauvegarde horodatée avant toute modification d'un fichier existant.
- [ ] Corpus Aut. 2026 non modifié (SHA-256 avant et après).
- [ ] Aucun secret dans le dépôt : gitleaks code 0.
- [ ] Commits au seul nom de Bernard Feugang Noussi, sans trailer d'agent.
- [ ] Seuils E5 atteints et mesurés sur le jeu d'or.
- [ ] Documentation en MD et HTML (5 thèmes, retour en haut).
- [ ] Chaque PASS appuyé sur une commande rejouable.
"""),
}

B = {
"document-cadre": ("Document cadre : Process Assistant", """
## But
Je construis un assistant qui lit les documents de processus dans SharePoint et donne à chaque employé un plan pas à pas, avec la source de chaque étape.

## Nature du projet
C'est un projet test. Les documents SharePoint utilisés sont fictifs.
La source est la fiche « Process Assistant - Project Overview ».

## Problème
Les processus sont écrits, mais dispersés dans beaucoup de fichiers PDF et Word.
Les employés demandent au gestionnaire au lieu de chercher, et les étapes varient d'un site à l'autre.

## Périmètre v1
- Inclus : boîte « que veux-tu faire ? » en anglais ou en français, plan numéroté et sourcé, discussion de suivi.
- Inclus : écran du responsable de processus (ajouter, modifier, approuver, retirer), synchro SharePoint, tableau de bord admin.
- Inclus : étiquette de système Odoo ou NKS avec date d'effet, pour la bascule d'avril 2027.
- Exclu : agir dans Odoo, NKS ou le POS. L'assistant guide, les gens font le travail.

## Utilisateurs
| Groupe | Besoin |
|---|---|
| Personnel de cour et de site | procédures quotidiennes, souvent sur téléphone |
| Gestionnaires | tâches rares, approbations, audits |
| Centre d'appels et acheteurs | réponse juste pendant l'appel |
| Siège (Finances, RH, TI) | processus entre services |
| Nouveaux employés | apprendre la bonne façon de faire |
| Responsables de processus et PMO | administration et lacunes |

## Accès
Une seule appli web HTML avec authentification unique Microsoft 365, publiée en onglet Teams, en composant SharePoint et par URL directe.

## Rôles
Propriétaire : Bernard Feugang Noussi. Planificateur-vérificateur : Claude Opus 5.5. Exécutant : agent distinct mandaté par fichier.
"""),
"cahier-des-charges": ("Cahier des charges : Process Assistant", """
## Exigences fonctionnelles
| ID | Exigence | Métrique mesurable | Seuil pilote |
|---|---|---|---|
| F1 | Plan pas à pas depuis un objectif en texte libre (EN ou FR) | questions du jeu de test qui donnent un plan numéroté | ≥ 95 % |
| F2 | Chaque étape cite document et page avec lien SharePoint | étapes avec citation exacte | ≥ 95 % |
| F3 | Refus « non couvert par nos documents » | refus corrects sur questions hors corpus | ≥ 90 % |
| F4 | Question de précision quand le site ou la province change la réponse | cas ambigus du jeu de test traités par une question | ≥ 80 % |
| F5 | Respect des permissions SharePoint | documents montrés sans droit d'accès | 0 |
| F6 | Synchro SharePoint (ajout, modification, retrait) | délai entre changement et index à jour | ≤ 15 min |
| F7 | Lecture PDF, Word, tableaux et texte dans les images (OCR) | pages du corpus fictif lues | 100 % |
| F8 | Écran du responsable avec approbation et historique | processus publiés sans approbation | 0 |
| F9 | Version par système et date d'effet (Odoo, NKS) | réponses sur la mauvaise version au jour J | 0 |
| F10 | Rapport de préparation NKS | documents citant encore Odoo, listés par responsable | 100 % détectés sur le corpus fictif |
| F11 | Cocher, enregistrer, imprimer, exporter en PDF | export PDF valide | 100 % |
| F12 | Avis pouce haut ou bas par réponse | avis enregistrés et visibles dans l'admin | 100 % |

## Objectifs d'affaires (cibles proposées, à fixer sur une base de référence)
| Objectif | Mesure | Cible |
|---|---|---|
| Trouver « comment faire » | temps médian | < 1 min |
| Moins de questions routinières aux gestionnaires et au PMO | volume mensuel | -70 % |
| Révéler les documents manquants | rapport de lacunes | 1 par mois |
| Bascule NKS | bonnes versions actives le jour J | 100 % |

## Exigences non fonctionnelles
- Temps de réponse p95 ≤ 8 s sur le jeu de test.
- Interface utilisable sur téléphone (largeur 360 px sans défilement horizontal).
- Aucun secret dans le dépôt : gitleaks code 0.
"""),
"plan-jalons": ("Plan par jalons : Process Assistant", """
| Jalon | But | Critère binaire de sortie | Preuve |
|---|---|---|---|
| J0 | Cadrer : corpus SharePoint fictif (PDF, Word, images), jeu de test ≥ 40 questions | corpus et jeu de test versionnés | preuves/j0/ |
| J1 | Ingestion et synchro (texte, tableaux, OCR) | 100 % des pages lues ; resynchro ≤ 15 min | preuves/j1/ |
| J2 | Plan sourcé et refus hors corpus | F1 ≥ 95 %, F2 ≥ 95 %, F3 ≥ 90 % | preuves/j2/ |
| J3 | Permissions et authentification M365 | F5 = 0 fuite | preuves/j3/ |
| J4 | Écran du responsable et versions Odoo/NKS | F8 = 0, F9 = 0 | preuves/j4/ |
| J5 | Interface web, Teams, SharePoint, téléphone | 3 points d'accès testés, 360 px sans défilement | preuves/j5/ |
| J6 | Admin, avis, rapport de lacunes et NKS | F10, F12 au vert | preuves/j6/ |
| J7 | Pilote et base de référence | mesures des objectifs d'affaires notées | preuves/j7/ |

Chaque jalon se ferme sur un PASS du vérificateur, rendu sur preuve machine.
"""),
"checklist-conformite": ("Checklist de conformité : Process Assistant", """
- [ ] Documents SharePoint 100 % fictifs, aucune donnée réelle d'entreprise.
- [ ] Plan écrit et gelé avant exécution, exécutant distinct du vérificateur.
- [ ] Signature agent-ledger au début et à la fin de chaque intervention.
- [ ] Sauvegarde horodatée avant toute modification d'un fichier existant.
- [ ] Dépôt privé bernyforce/process-assistant.
- [ ] Aucun secret dans le dépôt : gitleaks code 0.
- [ ] Commits au seul nom de Bernard Feugang Noussi, sans trailer d'agent.
- [ ] Permissions SharePoint respectées (F5 = 0).
- [ ] Documentation en MD et HTML (5 thèmes, retour en haut).
- [ ] Chaque PASS appuyé sur une commande rejouable.
"""),
}

CSS = """:root{--bg:#f5f5f7;--fg:#1d1d1f;--card:#fff;--acc:#0066cc;--bd:#d2d2d7;--f:-apple-system,system-ui,sans-serif}
[data-theme=win98]{--bg:#008080;--fg:#000;--card:#c0c0c0;--acc:#000080;--bd:#808080;--f:"MS Sans Serif",Tahoma,sans-serif}
[data-theme=winxp]{--bg:#3a6ea5;--fg:#000;--card:#ece9d8;--acc:#0a246a;--bd:#7f9db9;--f:Tahoma,sans-serif}
[data-theme=linuxmint]{--bg:#f2f2f2;--fg:#303030;--card:#fff;--acc:#5aa02c;--bd:#ccc;--f:Ubuntu,sans-serif}
[data-theme=void]{--bg:#0b0d12;--fg:#e8eaf0;--card:#151922;--acc:#7cc4ff;--bd:#2a3140;--f:system-ui,sans-serif}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 var(--f)}main{max-width:900px;margin:0 auto;padding:16px;background:var(--card)}
a{color:var(--acc)}table{border-collapse:collapse;width:100%;display:block;overflow-x:auto}td,th{border:1px solid var(--bd);padding:6px;text-align:left}
.theme-selector{font:inherit;font-size:1rem;padding:.3rem .5rem;margin-bottom:12px;max-width:100%;border:1px solid currentColor;border-radius:4px;cursor:pointer}code{background:rgba(127,127,127,.15);padding:1px 4px}"""
THEMES = [("win98", "🪟 98"), ("winxp", "🐬 XP"), ("macos", "🍎 Mac"), ("linuxmint", "🍃 Mint"), ("void", "🌌 Void")]


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\.md\)", r'<a href="\2.html">\1</a>', s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def md2html(md):
    out, lines, i = [], md.strip().split("\n"), 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[-| ]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            out.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>" +
                       "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:]) + "</table>")
            continue
        if l.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                t = lines[i][2:]
                t = ("☐ " + t[4:]) if t.startswith("[ ] ") else t
                items.append(f"<li>{inline(t)}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        if l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.strip():
            out.append(f"<p>{inline(l)}</p>")
        i += 1
    return "\n".join(out)


def page(title, body, nav):
    btns = "".join(f'<option value="{k}">{v}</option>' for k, v in THEMES)
    return f"""<!doctype html><html lang="fr" data-theme="macos"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{CSS}</style>
<script>function T(t){{document.documentElement.dataset.theme=t;try{{localStorage.setItem('odtheme',t)}}catch(e){{}}}}try{{var s=localStorage.getItem('odtheme');if(s)document.documentElement.dataset.theme=s}}catch(e){{}}</script></head>
<body><main id="top"><select class="theme-selector" aria-label="Thème" onchange="T(this.value)">{btns}</select><script>try{{document.currentScript.previousElementSibling.value=document.documentElement.getAttribute("data-theme")||"macos"}}catch(e){{}}</script><p>{nav}</p><h1>{html.escape(title)}</h1>
{body}
<p><a href="#top">↑ Retour en haut</a></p></main></body></html>
"""


def build(docs, d, proj, index_name):
    d = pathlib.Path(d)
    d.mkdir(parents=True, exist_ok=True)
    nav = " · ".join(f'<a href="{k}.html">{t.split(" :")[0]}</a>' for k, (t, _) in docs.items())
    items = []
    for k, (t, md) in docs.items():
        md = md.strip() + "\n\nVersion 1, 2026-12-10. Statut : initialisation.\n"
        (d / f"{k}.md").write_text(f"# {t}\n\n{md}")
        (d / f"{k}.html").write_text(page(t, md2html(md), nav))
        items.append(f"- [{t}]({k}.md)")
    intro = {"RAG de référence": "Documents d'initialisation du RAG de référence local.",
             "Process Assistant": "Projet test : assistant qui transforme un objectif en plan pas à pas sourcé, à partir de documents SharePoint fictifs."}[proj]
    md = f"{intro}\n\n## Documents d'initialisation\n" + "\n".join(items) + "\n"
    (d / f"{index_name}.md").write_text(f"# {proj}\n\n{md}")
    (d / f"{index_name}.html").write_text(page(proj, md2html(md), nav))


build(A, sys.argv[1], "RAG de référence", "index")
build(B, sys.argv[2], "Process Assistant", "README")
