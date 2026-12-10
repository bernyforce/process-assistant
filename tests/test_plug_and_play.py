import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from outils_tests import Env


def _dossier(contenus):
    d = Path(tempfile.mkdtemp())
    for nom, t in contenus.items():
        (d / nom).write_text(t, encoding="utf-8")
    return d


class TestPlugAndPlay(unittest.TestCase):
    def setUp(self):
        self.srv = FauxServeur()
        self.env = Env(self.srv.base_url)

    def tearDown(self):
        self.srv.arreter()
        self.env.fermer()

    def test_cycle_complet(self):
        d1 = _dossier({"a.txt": "alpha unique aaa", "b.md": "bravo unique bbb", "c.txt": "charlie unique ccc"})
        code, out, err = self.env.cli("connect", str(d1))
        self.assertEqual(code, 0, err)
        self.assertEqual(self.env.cli("connect", str(d1))[0], 0)  # idempotent
        self.assertEqual(Path(self.env.vars["RAG_DOSSIERS"]).read_text().count("collection:"), 1)
        code, l, err = self.env.update()
        self.assertEqual((code, l[0]["traites"], l[0]["pris_en_charge"], l[0]["passages"]), (0, 3, 3, 3), err)
        code, l, _ = self.env.update()
        self.assertEqual((l[0]["traites"], l[0]["inchanges"]), (0, 3))
        (d1 / "a.txt").write_text("alpha modifié", encoding="utf-8")
        code, l, _ = self.env.update()
        self.assertEqual((l[0]["traites"], l[0]["inchanges"]), (1, 2))
        (d1 / "c.txt").unlink()
        code, l, _ = self.env.update()
        self.assertEqual((l[0]["retires"], l[0]["traites"], l[0]["passages"]), (1, 0, 2))

    def test_deux_dossiers_disconnect(self):
        d1 = _dossier({"un.txt": "premier dossier uniquement"})
        d2 = _dossier({"deux.txt": "second dossier uniquement"})
        for d in (d1, d2):
            self.assertEqual(self.env.cli("connect", str(d))[0], 0)
        code, l, err = self.env.update()
        self.assertEqual((code, len(l)), (0, 2), err)
        code, out, _ = self.env.cli("search", "dossier uniquement")
        self.assertIn("un.txt", out)
        self.assertIn("deux.txt", out)
        self.assertEqual(self.env.cli("disconnect", str(d1))[0], 0)
        code, out, _ = self.env.cli("search", "dossier uniquement")
        self.assertNotIn("un.txt", out)
        self.assertIn("deux.txt", out)
        restantes = list((Path(self.env.vars["RAG_DATA"]) / "collections").iterdir())
        self.assertEqual(len(restantes), 1)

    def test_fichier_illisible_liste(self):
        d = _dossier({"ok.txt": "contenu valide"})
        (d / "vide.txt").write_text("", encoding="utf-8")
        (d / "mauvais.pdf").write_bytes(b"pas un pdf")
        self.env.cli("connect", str(d))
        code, l, err = self.env.update()
        self.assertEqual((l[0]["traites"], l[0]["illisibles"]), (1, 2), err)
        coll = l[0]["collection"]
        liste = json.loads((Path(self.env.vars["RAG_DATA"]) / "collections" / coll / "illisibles.json").read_text())
        self.assertEqual({e["relatif"] for e in liste}, {"vide.txt", "mauvais.pdf"})
        self.assertTrue((Path(self.env.vars["RAG_DATA"]) / "journal.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
