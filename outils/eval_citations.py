"""Évaluation des citations, verdict binaire. Usage : python outils/eval_citations.py [--jeu CSV] [--seuils JSON] [--sortie DOSSIER]
Pour chaque question texte et version du jeu d'or : `rag ask --json`, puis citation exacte (bon fichier ET bonne page)
et mauvaise version (Odoo contre NKS). Pas de juge LLM : la mesure est mécanique. Écrit preuves/eval-citations-<horodatage>.json.
Code 0 si PASS, 1 si FAIL."""
import argparse
import csv
import datetime
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluer import RACINE, _rag, citation_exacte  # noqa: E402

CATS = ("texte", "version")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--jeu", default=str(RACINE / "preuves/phase-0/jeu-or.csv"))
    p.add_argument("--seuils", default=str(RACINE / "outils/seuils-eval-citations.json"))
    p.add_argument("--sortie", default=str(RACINE / "preuves"))
    a = p.parse_args(argv)
    seuils = json.loads(Path(a.seuils).read_text(encoding="utf-8"))
    lignes = [q for q in csv.DictReader(open(a.jeu, encoding="utf-8")) if q["categorie"] in CATS]
    t0, res = time.time(), []
    for q in lignes:
        r = {"id": q["id"], "categorie": q["categorie"]}
        try:
            rep = _rag("ask", q["question"], "--json", *(["--date", q["date"]] if q.get("date") else []))
            r["sources"] = rep["sources"]
            r["citation_exacte"] = citation_exacte(rep["sources"], q["fichier"], q["page"])
            if q["categorie"] == "version":
                autre = "NKS" if "Odoo" in q["fichier"] else "Odoo"
                r["mauvaise_version"] = any(autre in s["fichier"] for s in rep["sources"])
        except Exception as e:  # une question en erreur compte comme citation fausse
            r.update(erreur=str(e)[:300], citation_exacte=False)
        res.append(r)
    n = len(res)
    m = {"n_questions": n,
         "citations_exactes": round(sum(r["citation_exacte"] for r in res) / n, 4) if n else 0.0,
         "mauvaise_version": sum(1 for r in res if r.get("mauvaise_version")),
         "erreurs": sum(1 for r in res if "erreur" in r),
         "hors_droits": "non_applicable (aucun test hors droits dans le jeu d'or)",
         "duree_s": round(time.time() - t0, 1)}
    ok = (m["citations_exactes"] >= seuils["citations_exactes_min"] and m["mauvaise_version"] <= seuils["mauvaise_version_max"]
          and m["erreurs"] <= seuils["erreurs_max"])
    sortie = {"date": datetime.datetime.now().isoformat(timespec="seconds"), "verdict": "PASS" if ok else "FAIL",
              "seuils": seuils, "metriques": m, "detail": res}
    dossier = Path(a.sortie)
    dossier.mkdir(parents=True, exist_ok=True)
    f = dossier / f"eval-citations-{datetime.datetime.now():%Y-%m-%d-%H%M%S}.json"
    f.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"verdict": sortie["verdict"], "fichier": str(f), **{k: v for k, v in m.items() if k != "hors_droits"}}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
