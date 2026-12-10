"""Module réponse : réponse citée [n] ou refus."""
import re

from . import client
from .contrats import valider

REFUS = "Non couvert par les documents indexés."


def repondre(question, resultats, reglages):
    """Rend {texte, refus, sources}. Refus si rien n'est trouvé ou si le cosinus max est sous le seuil."""
    if not resultats or max(r["cosinus"] for r in resultats) < reglages["seuil_refus"]:
        return valider("reponse", {"texte": REFUS, "refus": True, "sources": []})
    contexte = "\n\n".join(f"[{i}] {r['texte']}" for i, r in enumerate(resultats, start=1))
    systeme = ("Réponds seulement à partir des passages fournis. Cite [n] après chaque phrase. "
               f"Si les passages ne permettent pas de répondre, écris exactement : {REFUS}")
    msgs = [{"role": "system", "content": systeme},
            {"role": "user", "content": f"Passages :\n{contexte}\n\nQuestion : {question}"}]
    opts = {"temperature": 0}
    if client.bloc("reponse").get("fournisseur") == "local":
        opts["chat_template_kwargs"] = {"enable_thinking": False}
    texte = client.chat("reponse", msgs, **opts).strip()
    if REFUS in texte:
        return valider("reponse", {"texte": REFUS, "refus": True, "sources": []})
    cites = sorted({int(n) for n in re.findall(r"\[(\d+)\]", texte) if 1 <= int(n) <= len(resultats)})
    sources = [{"n": n, "fichier": resultats[n - 1]["relatif"], "page": resultats[n - 1]["page"],
                "collection": resultats[n - 1]["collection"]} for n in (cites or range(1, len(resultats) + 1))]
    return valider("reponse", {"texte": texte, "refus": False, "sources": sources})
