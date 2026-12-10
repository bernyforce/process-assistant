import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from outils_tests import Env


class TestExportImport(unittest.TestCase):
    def setUp(self):
        self.srv = FauxServeur()
        self.e1 = Env(self.srv.base_url)
        self.e2 = Env(self.srv.base_url)

    def tearDown(self):
        self.srv.arreter()
        self.e1.fermer()
        self.e2.fermer()

    def test_memes_resultats(self):
        d = Path(tempfile.mkdtemp()).resolve()
        (d / "a.txt").write_text("le renard brun saute", encoding="utf-8")
        (d / "b.txt").write_text("la tortue lente avance", encoding="utf-8")
        self.e1.cli("connect", str(d))
        self.assertEqual(self.e1.update()[0], 0)
        archive = str(Path(self.e1.tmp.name) / "export.tar.gz")
        code, _, err = self.e1.cli("export", archive)
        self.assertEqual(code, 0, err)
        nouveau = str(Path(tempfile.mkdtemp()).resolve())
        code, _, err = self.e2.cli("import", archive, "--remap", f"{d}={nouveau}")
        self.assertEqual(code, 0, err)
        r1 = self.e1.cli("search", "renard brun")[1]
        r2 = self.e2.cli("search", "renard brun")[1]
        self.assertTrue(r1.strip())
        self.assertEqual(r1, r2)
        self.assertIn(nouveau, Path(self.e2.vars["RAG_DOSSIERS"]).read_text())

    def test_manifeste_altere_refuse(self):
        d = Path(tempfile.mkdtemp())
        (d / "a.txt").write_text("contenu", encoding="utf-8")
        self.e1.cli("connect", str(d))
        self.e1.update()
        archive = Path(self.e1.tmp.name) / "export.tar.gz"
        self.e1.cli("export", str(archive))
        with tempfile.TemporaryDirectory() as t:
            with tarfile.open(archive) as tf:
                tf.extractall(t, filter="data")
            (Path(t) / "config.yaml").write_text("altere: true\n", encoding="utf-8")
            mauvais = Path(self.e1.tmp.name) / "mauvais.tar.gz"
            with tarfile.open(mauvais, "w:gz") as tf:
                for p in Path(t).rglob("*"):
                    if p.is_file():
                        tf.add(str(p), arcname=str(p.relative_to(t)))
        code, _, err = self.e2.cli("import", str(mauvais))
        self.assertEqual(code, 1)
        self.assertIn("Manifeste invalide", err)


if __name__ == "__main__":
    unittest.main()
