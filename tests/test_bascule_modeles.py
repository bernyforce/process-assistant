import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from faux_serveur import FauxServeur
from outils_tests import Env, bloc, ecrire_modeles

from rag import client, config, vision


class TestBascule(unittest.TestCase):
    def setUp(self):
        self.a, self.b = FauxServeur(), FauxServeur()
        self.env = Env(self.a.base_url)
        self.env.appliquer()

    def tearDown(self):
        self.a.arreter()
        self.b.arreter()
        self.env.fermer()

    def _ecrire(self, *, rep=None, emb=None, vis=None):
        """Écrit modeles.yaml : seul le bloc du rôle indiqué pointe vers B ; les autres restent sur A."""
        r, e, v = bloc(self.a.base_url, "rep-a"), bloc(self.a.base_url, "emb-a"), bloc(self.a.base_url, "vis-a")
        if rep:
            r = bloc(self.b.base_url, rep)
        if emb:
            e = bloc(self.b.base_url, emb)
        if vis:
            v = bloc(self.b.base_url, vis)
        ecrire_modeles(self.env.vars["RAG_MODELES"], r, e, v)

    def test_reponse(self):
        client.chat("reponse", [{"role": "user", "content": "x"}])
        self.assertEqual(self.a.modeles_recus("/chat/completions"), ["rep-a"])
        self._ecrire(rep="rep-b")
        client.chat("reponse", [{"role": "user", "content": "x"}])
        self.assertEqual(self.b.modeles_recus("/chat/completions"), ["rep-b"])
        self.assertEqual(len(self.a.modeles_recus("/chat/completions")), 1)

    def test_embeddings(self):
        client.embeddings("embeddings", ["x"])
        self.assertEqual(self.a.modeles_recus("/embeddings"), ["emb-a"])
        self._ecrire(emb="emb-b")
        client.embeddings("embeddings", ["x"])
        self.assertEqual(self.b.modeles_recus("/embeddings"), ["emb-b"])

    def test_vision(self):
        from PIL import Image
        img = Path(tempfile.mkdtemp()) / "i.png"
        Image.new("RGB", (40, 20), "white").save(img)
        reg = config.reglages()
        vision.lire(img, reg)
        self.assertEqual(self.a.modeles_recus("/chat/completions"), ["vis-a"])
        self._ecrire(vis="vis-b")
        vision.lire(img, reg)
        self.assertEqual(self.b.modeles_recus("/chat/completions"), ["vis-b"])

    def test_changement_embeddings_refuse_update(self):
        dossier = Path(tempfile.mkdtemp())
        (dossier / "a.txt").write_text("contenu de test sur les embeddings", encoding="utf-8")
        self.assertEqual(self.env.cli("connect", str(dossier))[0], 0)
        code, lignes, err = self.env.update()
        self.assertEqual((code, lignes[0]["traites"]), (0, 1), err)
        self._ecrire(emb="emb-b")
        code, lignes, err = self.env.update()
        self.assertEqual(code, 2)
        self.assertIn("AVERTISSEMENT", err)
        code, lignes, err = self.env.update("--full")
        self.assertEqual((code, lignes[0]["traites"]), (0, 1), err)
        self.assertEqual(self.b.modeles_recus("/embeddings")[-1], "emb-b")


if __name__ == "__main__":
    unittest.main()
