import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from outils_tests import Env

from rag import contrats, config, decoupage, extraction, ingestion, recherche, reponse, vision


class TestContrats(unittest.TestCase):
    def setUp(self):
        self.srv = FauxServeur()
        self.env = Env(self.srv.base_url)
        self.env.appliquer()
        self.reg = config.reglages()
        self.dossier = Path(tempfile.mkdtemp())
        (self.dossier / "a.txt").write_text("Le chat dort sur le canapé du salon.\nLe chien aboie dans le jardin.", encoding="utf-8")
        (self.dossier / "b.md").write_text("# Titre\nLes passages sont découpés selon la taille demandée. " * 60, encoding="utf-8")
        (self.dossier / "x.zip").write_bytes(b"zz")

    def tearDown(self):
        self.srv.arreter()
        self.env.fermer()

    def test_non_conforme_leve_valueerror(self):
        for nom, obj in (("fichier", {}), ("unite", {"relatif": "a", "page": "1", "type": "t", "texte": "x"}),
                         ("passage", {"id": 3}), ("vision", None), ("resultat", {"id": "a"}),
                         ("reponse", {"texte": "a", "refus": "non", "sources": []}), ("inconnu", {})):
            with self.assertRaises(ValueError, msg=nom):
                contrats.valider(nom, obj)

    def test_ingestion(self):
        recs = list(ingestion.parcourir("c", self.dossier, self.reg))
        for r in recs:
            contrats.valider("fichier", r)
        st = {r["relatif"]: r["statut"] for r in recs}
        self.assertEqual(st["a.txt"], "pris_en_charge")
        self.assertEqual(st["x.zip"], "exclu_extension")

    def test_extraction_et_decoupage(self):
        unites = extraction.extraire(self.dossier / "b.md", "b.md", self.reg)
        for u in unites:
            contrats.valider("unite", u)
        passages = decoupage.decouper(unites, self.reg)
        self.assertGreater(len(passages), 1)
        for p in passages:
            contrats.valider("passage", p)
            self.assertTrue(p["texte"].startswith("[b.md, page 1]"))
        with self.assertRaises(ValueError):
            decoupage.decouper([{"relatif": "a"}], self.reg)

    def test_vision(self):
        from PIL import Image
        img = self.dossier / "i.png"
        Image.new("RGB", (60, 30), "white").save(img)
        v = vision.lire(img, self.reg)
        contrats.valider("vision", v)
        self.assertEqual(v["modele"], "vis-a")
        unites = extraction.extraire(img, "i.png", self.reg)
        self.assertTrue(unites)
        for u in unites:
            contrats.valider("unite", u)
            self.assertEqual(u["type"], "image")
            self.assertIn("[Description]", u["texte"])

    def test_recherche_reponse(self):
        code, _, err = self.env.cli("connect", str(self.dossier))
        self.assertEqual(code, 0, err)
        code, lignes, err = self.env.update()
        self.assertEqual(code, 0, err)
        res = recherche.chercher("chat canapé", self.reg)
        self.assertTrue(res)
        for r in res:
            contrats.valider("resultat", r)
        rep = reponse.repondre("chat ?", res, self.reg)
        contrats.valider("reponse", rep)
        self.assertFalse(rep["refus"])
        self.assertTrue(rep["sources"])
        refus = reponse.repondre("q", [], self.reg)
        self.assertTrue(refus["refus"])
        self.assertEqual(refus["texte"], reponse.REFUS)


if __name__ == "__main__":
    unittest.main()
