import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from outils_tests import Env, bloc, ecrire_modeles

from rag import cockpit, config


class FauxOllama:
    """Faux Ollama : /api/ps, /api/generate et /api/embed avec keep_alive, état en mémoire."""

    def __init__(self):
        self.charges = set()
        s = self

        class H(BaseHTTPRequestHandler):
            def _j(self, o, c=200):
                b = json.dumps(o).encode()
                self.send_response(c)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def do_GET(self):
                if self.path == "/api/ps":
                    return self._j({"models": [{"name": m + ":latest", "size": 1000} for m in s.charges]})
                if self.path == "/v1/models":
                    return self._j({"data": []})
                self._j({}, 404)

            def do_POST(self):
                corps = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path in ("/api/generate", "/api/embed"):
                    (s.charges.discard if corps["keep_alive"] == 0 else s.charges.add)(corps["model"])
                    return self._j({})
                self._j({}, 404)

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}/v1"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def arreter(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class TestCockpit(unittest.TestCase):
    def setUp(self):
        self.oll, self.fs = FauxOllama(), FauxServeur()
        self.env = Env(self.fs.base_url)
        self.env.appliquer()
        self.modeles = Path(self.env.vars["RAG_MODELES"])
        ecrire_modeles(self.modeles, bloc(self.fs.base_url, "rep-a"), bloc(self.oll.url, "emb-a"), bloc(self.fs.base_url, "vis-a"))

    def tearDown(self):
        self.oll.arreter()
        self.fs.arreter()
        self.env.fermer()

    def test_charger_decharger_recharger(self):
        self.assertFalse(cockpit.etat_role("embeddings", config.modeles()["embeddings"])["charge"])
        self.assertTrue(cockpit.agir("embeddings", "charger")[0])
        e = cockpit.etat_role("embeddings", config.modeles()["embeddings"])
        self.assertTrue(e["charge"] and e["repond"] and e["memoire"] == 1000)
        self.assertTrue(cockpit.agir("embeddings", "decharger")[0])
        self.assertFalse(cockpit.etat_role("embeddings", config.modeles()["embeddings"])["charge"])
        self.assertTrue(cockpit.agir("embeddings", "redemarrer")[0])
        self.assertTrue(cockpit.etat_role("embeddings", config.modeles()["embeddings"])["charge"])
        self.assertEqual([e["action"] for e in cockpit.evenements()], ["charger", "decharger", "decharger", "charger"])

    def test_serveur_simple_bouton_desactive(self):
        ok, msg = cockpit.agir("reponse", "decharger")
        self.assertFalse(ok)
        self.assertIn("serveur simple", msg)
        self.assertEqual(cockpit.evenements(), [])

    def test_actif_le(self):
        for h, r, m in [("2026-12-01T10:00:00", "reponse", "A"), ("2026-12-05T10:00:00", "reponse", "B"),
                        ("2026-12-07T10:00:00", "embeddings", "E2")]:
            cockpit.journaliser_modele(r, m, "bascule", "test", horodatage=h)
        cockpit.journaliser_modele("reponse", "Z", "charger", "test", horodatage="2026-12-06T00:00:00")
        self.assertEqual(cockpit.actif_le("2026-12-02T00:00:00"), {"reponse": "A"})
        self.assertEqual(cockpit.actif_le("2026-12-06T12:00:00"), {"reponse": "B"})
        self.assertEqual(cockpit.actif_le("2026-12-08T00:00:00"), {"reponse": "B", "embeddings": "E2"})
        self.assertEqual(cockpit.actif_le("2026-11-01T00:00:00"), {})

    def test_bascule_ecrit_yaml_et_sauvegarde(self):
        avant = self.modeles.read_bytes()
        sauve = cockpit.basculer("reponse", "autre-modele")
        self.assertEqual(config.modeles()["reponse"]["modele"], "autre-modele")
        self.assertEqual(config.modeles()["embeddings"]["modele"], "emb-a")
        self.assertEqual(Path(sauve).read_bytes(), avant)
        self.assertEqual(Path(sauve).parent.name, ".backups")
        e = cockpit.evenements()[-1]
        self.assertEqual((e["role"], e["modele"], e["action"]), ("reponse", "autre-modele", "bascule"))
        with self.assertRaises(KeyError):
            cockpit.basculer("inconnu", "x")


if __name__ == "__main__":
    unittest.main()
