"""Module recherche : hybride cosinus + BM25 (FTS5), fusion RRF (k=60), sur toutes les collections."""
import re

import numpy as np

from . import client, index, reclassement
from .contrats import valider

K_RRF = 60
CANDIDATS = 30


def _requete_fts(question):
    mots = re.findall(r"\w{3,}", question.lower(), flags=re.UNICODE)
    return " OR ".join('"' + m.replace('"', "") + '"' for m in dict.fromkeys(mots))


def chercher(question, reglages, collections=None):
    """Rend une liste de « resultat » triée par score RRF décroissant (au plus top_k)."""
    noms = collections or index.collections_existantes()
    if not noms:
        return []
    q = np.asarray(client.embeddings("embeddings", [question])[0], dtype=np.float32)
    q = q / (float(np.linalg.norm(q)) or 1.0)
    infos, dense, lexical = {}, [], []
    fts = _requete_fts(question)
    for nom in noms:
        ix = index.Index(nom, creer=False)
        try:
            lignes, m = ix.matrice()
            if not lignes:
                continue
            if m.shape[1] != q.shape[0]:
                raise ValueError(f"dimension des embeddings ({q.shape[0]}) différente de l'index {nom} ({m.shape[1]}) : lancez rag update --full")
            cos = m @ q
            for l, c in zip(lignes, cos):
                infos[(nom, l[0])] = (l, float(c))
            for i in np.argsort(-cos)[:CANDIDATS]:
                dense.append((float(cos[i]), nom, lignes[i][0]))
            if fts:
                for id_, score in ix.bm25(fts, CANDIDATS):
                    lexical.append((score, nom, id_))
        finally:
            ix.fermer()
    dense.sort(key=lambda t: -t[0])
    lexical.sort(key=lambda t: t[0])
    rrf = {}
    for rang, (_, nom, id_) in enumerate(dense[:CANDIDATS]):
        rrf[(nom, id_)] = rrf.get((nom, id_), 0.0) + 1.0 / (K_RRF + rang + 1)
    for rang, (_, nom, id_) in enumerate(lexical[:CANDIDATS]):
        rrf[(nom, id_)] = rrf.get((nom, id_), 0.0) + 1.0 / (K_RRF + rang + 1)
    resultats = []
    nb = CANDIDATS if reclassement.actif() else reglages["top_k"]
    for cle, s in sorted(rrf.items(), key=lambda kv: -kv[1])[:nb]:
        (id_, rel, page, typ, texte), cos = infos[cle]
        resultats.append(valider("resultat", {"id": id_, "collection": cle[0], "relatif": rel, "page": page, "type": typ,
                                              "texte": texte, "score": float(s), "cosinus": cos}))
    if reclassement.actif():
        resultats = reclassement.reclasser(question, resultats)[:reglages["top_k"]]
    return resultats
