"""Module plan : objectif en texte libre -> plan pas à pas numéroté et sourcé (fichier, page).
Ajouts au RAG de référence : version Odoo/NKS selon la date, question de clarification, refus hors corpus."""
import datetime
import os
import re
import sqlite3
import unicodedata

from . import client, config, recherche
from .contrats import valider
from .reponse import REFUS

REFUS_PLAN = "Not covered by our documents. / Non couvert par nos documents."
PROVINCES = ("quebec", "québec", "ontario", " qc", " on ")  # gardé pour compatibilité


def cite_province(question):
    """Vrai si la question nomme une province : Québec/Quebec/québec, Ontario, QC (mot entier, toute casse),
    ON (mot entier, en majuscules seulement, pour ne pas confondre avec la préposition anglaise « on »)."""
    plat = "".join(c for c in unicodedata.normalize("NFKD", question) if not unicodedata.combining(c)).lower()
    return bool(re.search(r"\b(quebec|ontario|qc)\b", plat) or re.search(r"\bON\b", question))
MARQUE_PROVINCE = ("varies by province", "varie selon la province")
_ENTETE = re.compile(r"(?:System|Système)\s*:\s*([\wÀ-ÿ ]+?)\s*\|\s*(?:Effective|En vigueur)\s*:\s*(\d{4}-\d{2}-\d{2})"
                     r"(?:\s*(?:to|au)\s*(\d{4}-\d{2}-\d{2}))?", re.I)
_VIDES = {"which", "what", "does", "with", "from", "this", "that", "have", "should", "quels", "quelle", "quelles", "comment", "pour", "dans", "doit", "faut", "step", "etape", "varies", "province", "the", "and", "what", "which", "does", "for", "with", "has", "les", "des", "une", "que", "quel", "quels", "pour", "faire", "est", "who", "can", "this", "that", "from"}
_MOTS_FR = {"de", "qui", "doit", "quand", "dans", "peut", "faut", "quoi", "il", "on", "le", "la", "les", "un", "une", "des", "du", "comment", "quel", "quelle", "est", "faire", "je", "dois", "pour", "que", "en", "au"}


def langue(question):
    """Devine la langue de la question (fr ou en) pour répondre dans la même langue.
    Deux petits mots français ou une lettre accentuée suffisent à dire « fr »."""
    mots = re.findall(r"\w+", question.lower())
    return "fr" if sum(m in _MOTS_FR for m in mots) >= 2 or re.search(r"[éèàçù]", question) else "en"


def date_question(question, date=None):
    """Date ISO écrite dans la question, sinon --date, sinon RAG_DATE, sinon aujourd'hui."""
    m = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", question)
    return (m and m.group(1)) or date or os.environ.get("RAG_DATE") or datetime.date.today().isoformat()


def entete_fichier(collection, relatif):
    """Lit l'en-tête de version (système, début, fin) sur la première page indexée du fichier."""
    db = config.dossier_collection(collection) / "index.db"
    try:
        cx = sqlite3.connect(str(db))
        lignes = cx.execute("SELECT texte FROM passages WHERE relatif=? ORDER BY page, rowid LIMIT 3", (relatif,)).fetchall()
        cx.close()
    except Exception:
        return None
    for (t,) in lignes:
        m = _ENTETE.search(t.replace("\n", " "))
        if m:
            return {"systeme": m.group(1).strip(), "debut": m.group(2), "fin": m.group(3)}
    return None


def en_vigueur(entete, jour):
    """Vrai si le document est valable au jour donné (dates ISO, comparées comme du texte).
    Sans en-tête de version, le document est toujours gardé : on ne jette rien par prudence."""
    if not entete:
        return True
    return entete["debut"] <= jour and (not entete["fin"] or jour <= entete["fin"])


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


def _racines(texte):
    """Racines de 5 lettres, sans accents, des mots d'au moins 4 lettres hors mots vides."""
    t = unicodedata.normalize("NFKD", texte.lower()).encode("ascii", "ignore").decode()
    return {m[:5] for m in re.findall(r"[a-z]{4,}", t) if m not in _VIDES}


def clarification(question, resultats, n=3):
    """Rend une question de précision si la réponse dépend de la province et que la question ne la donne pas.
    Étapes : 1) la question cite déjà une province : rien à demander ; 2) on cherche les lignes marquées
    « varies by province » dans les meilleurs passages ; 3) on ne demande que si une de ces lignes est
    parmi les plus proches de la question (mots en commun), pour ne pas déranger l'utilisateur à tort."""
    if cite_province(question):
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


def _refus():
    return valider("reponse", {"texte": REFUS_PLAN, "refus": True, "sources": [], "clarification": False, "etapes": []})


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


def planifier(question, reglages, date=None):
    """Point d'entrée du module : date du jour de référence, recherche, filtre de version, puis plan."""
    jour = date_question(question, date)
    res = filtrer_version(recherche.chercher(question, reglages), jour)
    rep = construire(question, res, reglages, jour)
    rep["date"] = jour
    return rep
