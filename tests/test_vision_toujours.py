import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from rag import vision


class TestVisionToujours(unittest.TestCase):
    def setUp(self):
        self.srv = FauxServeur()
        self.tmp = tempfile.TemporaryDirectory()
        self.f = Path(self.tmp.name) / "modeles.yaml"
        b = {"fournisseur": "local", "base_url": self.srv.base_url, "modele": "vv", "cle_env": "", "actif": True}
        self.f.write_text(yaml.safe_dump({"vision": b}), encoding="utf-8")
        self.ancien = os.environ.get("RAG_MODELES")
        os.environ["RAG_MODELES"] = str(self.f)
        self.img = Path(self.tmp.name) / "a.png"
        self.img.write_bytes(b"x")
        self.long = "texte tesseract tres long de plus de quarante caracteres, sans la valeur"

    def tearDown(self):
        self.srv.arreter()
        self.tmp.cleanup()
        if self.ancien is None:
            os.environ.pop("RAG_MODELES", None)
        else:
            os.environ["RAG_MODELES"] = self.ancien

    def _lire(self, toujours):
        r = {"tesseract_langues": "fra", "vision_si_ocr_moins_de": 40, "vision_toujours": toujours}
        with mock.patch.object(vision, "ocr", return_value=self.long):
            return vision.lire(self.img, r)

    def test_toujours_appelle_le_modele_et_garde_les_deux_textes(self):
        v = self._lire(True)
        self.assertEqual(len(self.srv.modeles_recus("/chat/completions")), 1)
        u = vision.unite_texte(v)
        self.assertTrue(u.startswith("[OCR] " + self.long))
        self.assertIn("[Texte lu par le modèle]", u)
        self.assertIn("[Description]", u)

    def test_faux_garde_le_comportement_d_avant(self):
        v = self._lire(False)
        self.assertEqual(len(self.srv.modeles_recus("/chat/completions")), 1)
        self.assertNotIn("ocr", v)
        self.assertTrue(vision.unite_texte(v).startswith("[Texte lu dans l'image]"))


if __name__ == "__main__":
    unittest.main()
