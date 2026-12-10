import os
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from rag import reclassement


class TestReclassement(unittest.TestCase):
    def setUp(self):
        self.srv = FauxServeur()
        self.tmp = tempfile.TemporaryDirectory()
        self.f = Path(self.tmp.name) / "modeles.yaml"
        self.ancien = os.environ.get("RAG_MODELES")
        os.environ["RAG_MODELES"] = str(self.f)
        self.cands = [{"texte": "un chat dort"}, {"texte": "aide maximale 25 000 dollars"}, {"texte": "rien"}]

    def tearDown(self):
        self.srv.arreter()
        self.tmp.cleanup()
        if self.ancien is None:
            os.environ.pop("RAG_MODELES", None)
        else:
            os.environ["RAG_MODELES"] = self.ancien

    def _ecrire(self, actif, url=None):
        b = {"fournisseur": "local", "base_url": url or self.srv.base_url, "modele": "rr", "cle_env": "", "actif": actif}
        self.f.write_text(yaml.safe_dump({"reranker": b}), encoding="utf-8")

    def test_ordre_change_quand_actif(self):
        self._ecrire(True)
        r = reclassement.reclasser("aide maximale", self.cands)
        self.assertEqual(r[0]["texte"], "aide maximale 25 000 dollars")
        self.assertTrue(any(p.endswith("/rerank") for p, _ in self.srv.requetes))

    def test_inactif_ordre_inchange_sans_appel(self):
        self._ecrire(False)
        self.assertEqual(reclassement.reclasser("aide maximale", self.cands), self.cands)
        self.assertEqual(self.srv.requetes, [])

    def test_repli_si_serveur_absent(self):
        self._ecrire(True, "http://127.0.0.1:9/v1")
        self.assertEqual(reclassement.reclasser("aide", self.cands), self.cands)


if __name__ == "__main__":
    unittest.main()
