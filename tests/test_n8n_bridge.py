import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from outils_tests import Env

from rag import cockpit, n8n_bridge


class FauxWebhookN8n:
    """Faux webhook n8n : enregistre l'événement reçu et rend l'identifiant d'exécution."""

    def __init__(self):
        self.recus = []
        serveur = self

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                corps = json.loads(self.rfile.read(n) or b"{}")
                serveur.recus.append((self.path, corps))
                rep = json.dumps({"ok": True, "workflow": "PaBridge01", "executionId": "exec-test-1"}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(rep)))
                self.end_headers()
                self.wfile.write(rep)

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}/webhook/pa-bridge"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def arreter(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class TestPontN8n(unittest.TestCase):
    def setUp(self):
        self.webhook = FauxWebhookN8n()
        self.plan = {"texte": "1. Fermer la caisse [1]", "etapes": [{"n": 1}], "sources": [{"fichier": "a.pdf", "page": 2}],
                     "refus": False, "clarification": False}

    def tearDown(self):
        self.webhook.arreter()
        os.environ.pop("PA_N8N_WEBHOOK", None)

    def test_desactive_sans_variable(self):
        os.environ.pop("PA_N8N_WEBHOOK", None)
        r = n8n_bridge.notifier("q", "2027-04-15", self.plan)
        self.assertFalse(r["configure"])
        self.assertFalse(r["ok"])
        self.assertEqual(self.webhook.recus, [])

    def test_evenement_et_aller_retour(self):
        r = n8n_bridge.notifier("How do I close the cash register?", "2027-04-15", self.plan, url=self.webhook.url)
        self.assertTrue(r["configure"] and r["ok"])
        self.assertEqual(r["http"], 200)
        self.assertEqual(r["execution_id"], "exec-test-1")
        chemin, corps = self.webhook.recus[-1]
        self.assertEqual(chemin, "/webhook/pa-bridge")
        self.assertEqual(corps["event"], "process_assistant.question")
        self.assertEqual(corps["source"], "process-assistant")
        self.assertEqual(corps["question"], "How do I close the cash register?")
        self.assertEqual(corps["date"], "2027-04-15")
        self.assertEqual(corps["etapes"], 1)
        self.assertEqual(corps["sources"], [{"fichier": "a.pdf", "page": 2}])

    def test_panne_n8n_ne_casse_pas(self):
        r = n8n_bridge.notifier("q", None, self.plan, url="http://127.0.0.1:1/webhook/pa-bridge", timeout=0.5)
        self.assertTrue(r["configure"])
        self.assertFalse(r["ok"])
        self.assertIsNone(r["http"])
        self.assertIsNotNone(r["erreur"])


class TestApiAsk(unittest.TestCase):
    def setUp(self):
        self.srv = FauxServeur()
        self.env = Env(self.srv.base_url)
        self.dossier = Path(tempfile.mkdtemp())
        (self.dossier / "ok.txt").write_text("contenu valide alpha", encoding="utf-8")
        self.env.cli("connect", str(self.dossier))
        self.env.update()
        self.webhook = FauxWebhookN8n()
        os.environ.update({"PA_N8N_WEBHOOK": self.webhook.url})
        self.env.appliquer()
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), cockpit.Gestionnaire)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        os.environ.pop("PA_N8N_WEBHOOK", None)
        self.webhook.arreter()
        self.srv.arreter()
        self.env.fermer()

    def _post(self, chemin, corps):
        req = urllib.request.Request(self.base + chemin, data=json.dumps(corps).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())

    def test_health(self):
        with urllib.request.urlopen(self.base + "/api/v1/health", timeout=5) as r:
            d = json.loads(r.read().decode())
        self.assertEqual(d["service"], "process-assistant")
        self.assertTrue(d["ok"])
        self.assertTrue(d["n8n_webhook_configure"])

    def test_ask_json_et_n8n(self):
        code, d = self._post("/api/v1/ask", {"question": "alpha", "date": "2027-04-15"})
        self.assertEqual(code, 200)
        self.assertTrue(d["ok"])
        self.assertIn("plan", d)
        self.assertTrue(d["n8n"]["ok"])
        self.assertEqual(d["n8n"]["execution_id"], "exec-test-1")
        self.assertEqual(self.webhook.recus[-1][1]["question"], "alpha")

    def test_question_vide_refusee(self):
        req = urllib.request.Request(self.base + "/api/v1/ask", data=b"{}",
                                     headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
