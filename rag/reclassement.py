"""Module reclassement : réordonne les meilleurs candidats par un reranker (rôle « reranker » de modeles.yaml).
Sans bloc actif, ou en cas d'échec du serveur, l'ordre d'entrée est conservé (repli sûr, erreur journalisée)."""
from . import client, config


def actif():
    b = config.modeles().get("reranker")
    return bool(b and b.get("actif"))


def reclasser(question, candidats):
    """Rend la liste des candidats triée par score décroissant du reranker (tri stable)."""
    if not candidats or not actif():
        return candidats
    try:
        scores = client.rerank("reranker", question, [c["texte"] for c in candidats])
    except Exception as e:  # repli : ordre RRF d'origine
        config.journaliser("reclassement", e)
        return candidats
    ordre = sorted(range(len(candidats)), key=lambda i: -scores[i])
    return [candidats[i] for i in ordre]
