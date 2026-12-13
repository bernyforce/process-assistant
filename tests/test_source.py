"""Route /source : sert seulement un fichier d'un dossier connecté ; /source/ouvrir vérifie l'origine."""
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag import cockpit, source


class TestSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = Path(cls.tmp.name)
        cls.corpus = t / "corpus"; (cls.corpus / "RH").mkdir(parents=True)
        (cls.corpus / "RH" / "a.pdf").write_bytes(b"%PDF-1.4 test")
        (cls.corpus / "RH" / "b.jpg").write_bytes(b"\xff\xd8\xff")
        (cls.corpus / "RH" / "c.docx").write_bytes(b"PK")
        (t / "secret.txt").write_text("hors corpus")
        (cls.corpus / "lien.txt").symlink_to(t / "secret.txt")
        cls.p = mock.patch.object(source.config, "dossiers", return_value=[{"chemin": str(cls.corpus)}])
        cls.p.start()
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), cockpit.Gestionnaire)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.p.stop(); cls.tmp.cleanup()

    def code(self, f, methode="GET", entetes=None):
        q = urllib.parse.urlencode({"f": f, "p": 2})
        try:
            if methode == "GET":
                r = urllib.request.urlopen(f"{self.url}/source?{q}", timeout=10)
            else:
                r = urllib.request.urlopen(urllib.request.Request(f"{self.url}/source/ouvrir", data=q.encode(), headers=entetes or {}), timeout=10)
            return r.status, r.headers.get("Content-Type")
        except urllib.error.HTTPError as e:
            return e.code, None

    def test_pdf_200(self):
        self.assertEqual(self.code("RH/a.pdf"), (200, "application/pdf"))

    def test_image_200(self):
        self.assertEqual(self.code("RH/b.jpg"), (200, "image/jpeg"))

    def test_point_point_403(self):
        self.assertEqual(self.code("../secret.txt")[0], 403)

    def test_hors_corpus_absolu_403(self):
        self.assertEqual(self.code(str(Path(self.tmp.name) / "secret.txt"))[0], 403)

    def test_lien_symbolique_403(self):
        self.assertEqual(self.code("lien.txt")[0], 403)

    def test_absent_404(self):
        self.assertEqual(self.code("RH/absent.pdf")[0], 404)

    def test_ouvrir_origine_etrangere_403(self):
        with mock.patch.object(source, "ouvrir_mac", return_value=0) as m:
            self.assertEqual(self.code("RH/c.docx", "POST", {"Host": "127.0.0.1:8765", "Origin": "http://evil.example"})[0], 403)
            m.assert_not_called()

    def test_ouvrir_ok_et_hors_corpus(self):
        with mock.patch.object(source, "ouvrir_mac", return_value=0) as m:
            h = {"Host": "127.0.0.1:8765", "Origin": "http://127.0.0.1:8765"}
            self.assertEqual(self.code("RH/c.docx", "POST", h)[0], 200)
            self.assertEqual(self.code("../secret.txt", "POST", h)[0], 403)
            m.assert_called_once()

    def test_liens(self):
        self.assertIn("#page=3", source.lien("RH/a.pdf", 3))
        self.assertIn("/source/ouvrir", source.lien("RH/c.docx", 1))
        self.assertIn("RH/c.docx, page 1</a>", source.lien("RH/c.docx", 1))


if __name__ == "__main__":
    unittest.main()
