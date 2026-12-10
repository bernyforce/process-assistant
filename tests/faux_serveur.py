"""Faux serveur compatible OpenAI (chat + embeddings), port libre, sans aucun modèle réel."""
import hashlib
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

DIM = 8


def vecteur(texte):
    h = hashlib.sha256(texte.encode("utf-8")).digest()
    return [(b - 127.5) / 127.5 for b in h[:DIM]]


class FauxServeur:
    def __init__(self):
        self.requetes = []  # (chemin, corps)
        serveur = self

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                corps = json.loads(self.rfile.read(n) or b"{}")
                serveur.requetes.append((self.path, corps))
                if self.path.endswith("/chat/completions"):
                    rep = {"choices": [{"message": {"role": "assistant", "content": "Réponse de test [1]."}}]}
                elif self.path.endswith("/embeddings"):
                    entree = corps["input"] if isinstance(corps["input"], list) else [corps["input"]]
                    rep = {"data": [{"index": i, "embedding": vecteur(t)} for i, t in enumerate(entree)]}
                elif self.path.endswith("/rerank"):
                    mots = set(corps["query"].lower().split())
                    rep = {"results": [{"index": i, "relevance_score": float(len(mots & set(d.lower().split())))}
                                       for i, d in enumerate(corps["documents"])]}
                else:
                    self.send_response(404)
                    self.end_headers()
                    return
                octets = json.dumps(rep).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(octets)))
                self.end_headers()
                self.wfile.write(octets)

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        self.port = self.httpd.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}/v1"
        self.fil = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.fil.start()

    def arreter(self):
        self.httpd.shutdown()
        self.httpd.server_close()

    def modeles_recus(self, suffixe):
        return [c["model"] for p, c in self.requetes if p.endswith(suffixe)]
