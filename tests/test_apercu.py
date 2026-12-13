"""Fiches des modèles (/api/modeles), page /plan et page /apprendre."""
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag import apercu, cockpit

YAML = """reponse:
  fournisseur: local
  base_url: http://127.0.0.1:9/v1
  modele: rep-x
  cle_env: ""
reranker:
  fournisseur: local
  base_url: http://127.0.0.1:9/v1
  modele: rr-x
  cle_env: ""
  actif: false
"""

LISTE = """## 1. Ce qu'est le RAG

1. **Titre vérifié**
   - Auteur : A | Année : 2020
   - URL : https://exemple.invalid/a
   - Type : papier | Niveau : débutant
   - Pourquoi : il explique.
   - vérifié le 2026-12-13 : page ouverte

2. **Titre non vérifié**
   - Auteur : B | Année : 2021
   - URL : https://exemple.invalid/b
   - Type : doc | Niveau : avancé
   - Pourquoi : pas encore.
"""


def faux_req(gguf):
    def req(url, corps=None, timeout=5):
        if url.endswith("/api/version"):
            return 404, None
        if url.endswith("/v1/models"):
            return 200, {"data": [{"id": "rep-x", "status": {"args": ["llama-server", "--model", gguf]}}]}
        return 0, None
    return req


class TestApercu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = Path(cls.tmp.name)
        (t / "modeles.yaml").write_text(YAML, encoding="utf-8")
        cls.ancien = os.environ.get("RAG_MODELES")
        os.environ["RAG_MODELES"] = str(t / "modeles.yaml")
        cls.gguf = t / "m.gguf"
        cls.gguf.write_bytes(b"x" * 1234)
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), cockpit.Gestionnaire)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        if cls.ancien is None:
            os.environ.pop("RAG_MODELES", None)
        else:
            os.environ["RAG_MODELES"] = cls.ancien
        cls.tmp.cleanup()

    def get(self, chemin):
        try:
            with urllib.request.urlopen(self.url + chemin, timeout=20) as r:
                return r.status, r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            return e.code, ""

    def test_fiche_lue_dans_modeles_yaml(self):
        f = {x["role"]: x for x in apercu.fiches(faux_req(str(self.gguf)))}
        self.assertEqual(set(f), {"reponse", "reranker"})
        self.assertEqual(f["reponse"]["modele"], "rep-x")
        self.assertTrue(f["reponse"]["actif"])
        self.assertFalse(f["reranker"]["actif"])
        self.assertIn("actif: false", f["reranker"]["effet_etat"])
        self.assertIn("modele: rr-x", f["reranker"]["changer"])

    def test_emplacement_par_status_args(self):
        em = apercu.emplacement({"base_url": "http://h:1/v1", "modele": "rep-x"}, faux_req(str(self.gguf)))
        self.assertEqual(em["chemin"], str(self.gguf))
        self.assertEqual(em["taille"], 1234)

    def test_emplacement_ollama_et_non_trouve(self):
        def req(url, corps=None, timeout=5):
            if url.endswith("/api/show"):
                return 200, {"modelfile": "# x\nFROM /blobs/sha256-abc\n"}
            return 0, None
        self.assertEqual(apercu.emplacement({"base_url": "http://h:1/v1", "modele": "bge-m3"}, req)["chemin"], "/blobs/sha256-abc")
        self.assertIsNone(apercu.emplacement({"base_url": "http://h:1/v1", "modele": "z"}, lambda *a, **k: (0, None))["chemin"])

    def test_api_modeles_json(self):
        c, t = self.get("/api/modeles")
        self.assertEqual(c, 200)
        d = json.loads(t)
        self.assertEqual([x["role"] for x in d], ["reponse", "reranker"])
        self.assertFalse(d[0]["repond"])  # port 9 : muet, sans bloquer
        self.assertIsNone(d[0]["emplacement"]["chemin"])

    def test_fragment_modeles_sans_attente(self):
        c, t = self.get("/fragment/modeles")
        self.assertEqual(c, 200)
        self.assertIn("fiche-direct?role=reponse", t)
        self.assertIn("/fragment/gestion", t)
        self.assertEqual(self.get("/fragment/fiche-direct?role=inconnu")[0], 400)

    def test_plan(self):
        c, t = self.get("/plan")
        self.assertEqual(c, 200)
        for mot in ("Découpage", "rep-x", "class='boite off'", "/plan/code/rag/plan.py", "rag/</code>",
                    "Où vivent les données", "theme-selector", "/apprendre"):
            self.assertIn(mot, t)

    def test_code_liste_blanche(self):
        self.assertEqual(self.get("/plan/code/rag/plan.py")[0], 200)
        self.assertEqual(self.get("/plan/code/dossiers.yaml")[0], 404)
        self.assertEqual(self.get("/plan/code/../../etc/passwd")[0], 404)

    def test_sources_seulement_verifiees(self):
        s = apercu.sources(LISTE)
        self.assertEqual([x["titre"] for x in s], ["Titre vérifié"])
        self.assertEqual((s[0]["auteur"], s[0]["annee"], s[0]["type"], s[0]["niveau"]), ("A", "2020", "papier", "débutant"))
        self.assertEqual(s[0]["theme"], "Ce qu'est le RAG")

    def test_apprendre(self):
        c, t = self.get("/apprendre")
        self.assertEqual(c, 200)
        self.assertIn("Pour aller plus loin", t)
        self.assertIn("theme-selector", t)

    def test_navigation(self):
        for chemin in ("/", "/visite"):
            t = self.get(chemin)[1]
            self.assertIn('href="/plan"', t)
            self.assertIn('href="/apprendre"', t)


if __name__ == "__main__":
    unittest.main()
