"""Client unique compatible OpenAI pour tous les rôles (reponse, embeddings, vision)."""
import json
import os
import time
import urllib.error
import urllib.request

from . import config


def bloc(role):
    b = config.modeles().get(role)
    if not b:
        raise KeyError(f"rôle absent de modeles.yaml: {role}")
    return b


def _post(b, chemin, corps):
    url = b["base_url"].rstrip("/") + chemin
    entetes = {"Content-Type": "application/json"}
    if b.get("cle_env"):
        valeur = os.environ.get(b["cle_env"], "")
        if valeur:
            entetes["Authorization"] = "Bearer " + valeur
    donnees = json.dumps(corps).encode("utf-8")
    derniere = None
    for essai in range(3):
        try:
            req = urllib.request.Request(url, data=donnees, headers=entetes, method="POST")
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429:
                raise RuntimeError(f"HTTP {e.code} sur {url}") from e
            derniere = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            derniere = e
        if essai < 2:
            time.sleep(1 + essai)  # attente croissante : 1 s puis 2 s
    raise RuntimeError(f"échec réseau après 3 essais sur {url}: {derniere}")


def chat(role, messages, **opts):
    """Rend le texte de la réponse. opts : temperature, max_tokens, chat_template_kwargs, etc."""
    b = bloc(role)
    corps = {"model": b["modele"], "messages": messages}
    corps.update(opts)
    rep = _post(b, "/chat/completions", corps)
    return rep["choices"][0]["message"]["content"] or ""


def embeddings(role, textes):
    """Rend une liste de vecteurs (un par texte, même ordre)."""
    b = bloc(role)
    rep = _post(b, "/embeddings", {"model": b["modele"], "input": list(textes)})
    donnees = sorted(rep["data"], key=lambda d: d.get("index", 0))
    return [d["embedding"] for d in donnees]


def rerank(role, question, documents):
    """Rend une liste de scores de pertinence (un par document, même ordre) via la route /rerank."""
    b = bloc(role)
    rep = _post(b, "/rerank", {"model": b["modele"], "query": question, "documents": list(documents)})
    scores = [0.0] * len(documents)
    for r in rep["results"]:
        scores[r["index"]] = float(r["relevance_score"])
    return scores
