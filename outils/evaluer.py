"""Évaluateur du RAG. Usage : python outils/evaluer.py --jeu preuves/phase-0/jeu-or.csv --sortie <dossier>
Pour chaque question : `rag ask --json` (et `rag search --json` pour retrouver les passages cités).
Mesures : fidélité (juge Qwen4-35B, OUI/NON), citations exactes, refus, temps. Les variables RAG_* sont héritées."""
import argparse
import csv
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
JUGE_URL = os.environ.get("JUGE_URL", "http://127.0.0.1:8000/v1/chat/completions")
JUGE_MODELE = os.environ.get("JUGE_MODELE", "Qwen4-35B-A3B-UD-Q4_K_M")
QUESTION_JUGE = ("La réponse générée contient-elle l'information attendue sans la contredire "
                 "ni ajouter de fait absent des passages cités ? Réponds seulement par OUI ou NON.")


def _rag(*args):
    r = subprocess.run([str(RACINE / "rag.sh"), *args], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])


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


def citation_exacte(sources, fichier_or, page_or):
    """Vrai si une des sources citées a le bon fichier ET la bonne page du jeu d'or.
    Le bon fichier seul ne suffit pas : l'utilisateur doit pouvoir ouvrir la page exacte."""
    for s in sources:
        if fichier_or.replace("\\", "/").endswith(s["fichier"]) and str(s["page"]) == str(page_or):
            return True
    return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jeu", required=True)
    p.add_argument("--sortie", required=True)
    a = p.parse_args()
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    lignes = list(csv.DictReader(open(a.jeu, encoding="utf-8")))
    res = []
    with open(sortie / "resultats.jsonl", "w", encoding="utf-8") as fo:
        for q in lignes:
            t0 = time.time()
            cat = q["categorie"]
            r = {"id": q["id"], "categorie": cat}
            try:
                args = ["ask", q["question"], "--json"] + (["--date", q["date"]] if q.get("date") else [])
                rep = _rag(*args)
                r["temps_s"] = round(time.time() - t0, 4)
                r["refus"] = bool(rep["refus"])
                r["clarification"] = bool(rep.get("clarification"))
                r["texte"] = rep["texte"]
                r["sources"] = rep["sources"]
                if cat in ("texte", "version"):
                    r["citation_exacte"] = citation_exacte(rep["sources"], q["fichier"], q["page"])
                    r["plan_numerote"] = bool(rep.get("etapes"))
                    r["fidele"] = False if (r["refus"] or r["clarification"]) else juger(
                        q["question"], q["reponse_attendue"], rep["texte"], rep.get("passages", []))
                if cat == "version":
                    autre = "NKS" if "Odoo" in q["fichier"] else "Odoo"
                    r["mauvaise_version"] = any(autre in s["fichier"] for s in rep["sources"])
            except Exception as e:
                r["erreur"] = str(e)[:300]
                r["temps_s"] = round(time.time() - t0, 4)
                r.update(citation_exacte=False, fidele=False, refus=False, clarification=False, plan_numerote=False)
            res.append(r)
            fo.write(json.dumps(r, ensure_ascii=False) + "\n")
            fo.flush()
    def taux(cats, cle):
        l = [r for r in res if r["categorie"] in cats]
        return round(sum(1 for r in l if r.get(cle)) / len(l), 4) if l else None
    temps = sorted(r["temps_s"] for r in res)
    m = {"n_questions": len(res), "n_avec_source": sum(1 for r in res if r["categorie"] in ("texte", "version")),
         "fidelite": taux(("texte", "version"), "fidele"), "citations_exactes": taux(("texte", "version"), "citation_exacte"),
         "plan_numerote": taux(("texte", "version"), "plan_numerote"),
         "refus": taux(("hors_corpus",), "refus"), "clarification": taux(("clarification",), "clarification"),
         "mauvaise_version": sum(1 for r in res if r.get("mauvaise_version")),
         "temps_moyen_s": round(sum(temps) / len(temps), 4), "temps_p95_s": temps[int(0.95 * (len(temps) - 1))],
         "erreurs": sum(1 for r in res if "erreur" in r)}
    (sortie / "metriques.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
