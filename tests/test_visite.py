"""Route /visite, vidéos en lecture seule et liste blanche des tests."""
import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag import cockpit, visite


class TestVisite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), cockpit.Gestionnaire)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def get(self, chemin, entetes=None):
        with urllib.request.urlopen(urllib.request.Request(self.url + chemin, headers=entetes or {}), timeout=10) as r:
            return r.status, r.headers, r.read()

    def post(self, corps):
        req = urllib.request.Request(self.url + "/visite/tester", data=corps.encode(), method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_page_et_themes(self):
        code, _, b = self.get("/visite")
        t = b.decode()
        self.assertEqual(code, 200)
        for th in ("win98", "winxp", "macos", "linuxmint", "void"):
            self.assertIn(f'value="{th}"', t)
        self.assertIn('href="#top"', t)
        self.assertIn("odtheme", self.get("/visite/js/theme.js")[2].decode())
        self.assertEqual(self.get("/visite/css/visite.css")[0], 200)

    def test_cartes_ordre(self):
        cs = json.loads(self.get("/visite/cartes.json")[2])
        self.assertEqual([c["num"] for c in cs], ["01", "02", "03", "04", "05", "06", "07", "P4", "P6"])
        for c in cs:
            self.assertIn(c["cle"], visite.LISTE_BLANCHE)
            self.assertTrue(c["essayer"].startswith("/?q="))

    def test_notebooks(self):
        cs = json.loads(self.get("/visite/cartes.json")[2])
        for c in cs:
            self.assertTrue(c["notebooks"], c["cle"])
            for n in c["notebooks"]:
                code, h, b = self.get(n["local"])
                self.assertEqual(code, 200)
                self.assertIn("cells", json.loads(b))
                self.assertTrue(n["colab"].endswith(n["local"].rsplit("/", 1)[1]))
                self.assertTrue(n["titre"], n["nom"])
            ordre = [visite.ORDRE_PHASES.index(n["phase"]) for n in c["notebooks"]]
            self.assertEqual(ordre, sorted(ordre))
        self.assertIn("/visite/notebook/process-assistant.ipynb", self.get("/visite")[2].decode())
        with self.assertRaises(urllib.error.HTTPError):
            self.get("/visite/notebook/..%2Fmodeles.ipynb")

    def test_essayer_prerempli(self):
        self.assertIn("/fragment/question?q=hello%20world", self.get("/?q=hello%20world")[2].decode())

    def test_liste_blanche_refuse(self):
        for corps in ("cle=rm%20-rf%20%2F", "cle=", "commande=ls", "cle=brancher%3Bls"):
            code, j = self.post(corps)
            self.assertEqual(code, 400, corps)
            self.assertIn("erreur", j)

    def test_liste_blanche_fixe(self):
        self.assertEqual(set(visite.LISTE_BLANCHE), {c[1] for c in visite.CARTES})
        for cmd in visite.LISTE_BLANCHE.values():
            self.assertIsInstance(cmd, list)

    def test_tester_pass(self):
        code, j = self.post("cle=garde-fous")
        self.assertEqual(code, 200)
        self.assertEqual(j["verdict"], "PASS", j["sortie"])

    def test_video_range(self):
        if not visite.video("01"):
            self.skipTest("dossier vidéos absent")
        code, h, b = self.get("/visite/video/01", {"Range": "bytes=0-99"})
        self.assertEqual(code, 206)
        self.assertEqual(len(b), 100)
        self.assertEqual(h["Content-Type"], "video/mp4")
        with self.assertRaises(urllib.error.HTTPError):
            self.get("/visite/video/..")


if __name__ == "__main__":
    unittest.main()
