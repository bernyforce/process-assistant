import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from outils_tests import Env


class TestPhase3(unittest.TestCase):
    def setUp(self):
        self.srv = FauxServeur()
        self.env = Env(self.srv.base_url)

    def tearDown(self):
        self.srv.arreter()
        self.env.fermer()

    def _dossier(self):
        d = Path(tempfile.mkdtemp())
        (d / "ok.txt").write_text("contenu valide alpha", encoding="utf-8")
        (d / "vide.txt").write_text("", encoding="utf-8")
        self.env.cli("connect", str(d))
        self.env.update()

    def test_search_json(self):
        self._dossier()
        code, out, err = self.env.cli("search", "alpha", "--json")
        self.assertEqual(code, 0, err)
        res = json.loads(out)
        self.assertIsInstance(res, list)
        self.assertTrue(res and res[0]["relatif"] == "ok.txt")

    def test_illisible_dans_journal(self):
        self._dossier()
        lignes = (Path(self.env.vars["RAG_DATA"]) / "journal.jsonl").read_text().splitlines()
        self.assertTrue(any("vide.txt" in json.loads(l)["fichier"] for l in lignes))


if __name__ == "__main__":
    unittest.main()
