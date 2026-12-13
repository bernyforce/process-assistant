"""Terminal intégré : ttyd sur 127.0.0.1 seulement, clé inconnue refusée par le script."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag import terminal, visite


class TestTerminal(unittest.TestCase):
    def test_ligne_ttyd_localhost(self):
        c = terminal.commande(7681, "jeton-test")
        self.assertEqual(c[c.index("-b") + 1], "/jeton-test")
        self.assertEqual(c[c.index("-i") + 1], "127.0.0.1")
        for opt in ("-W", "-a", "-O"):
            self.assertIn(opt, c)
        self.assertNotIn("0.0.0.0", c)

    def script(self, *args):
        return subprocess.run([str(terminal.SCRIPT), *args], capture_output=True, text=True, timeout=30)

    def test_cle_inconnue_refusee(self):
        p = self.script("inconnue", "0")
        self.assertEqual(p.returncode, 3); self.assertIn("Refus", p.stdout)

    def test_injection_refusee(self):
        for a in (("repondre;id", "0"), ("repondre", "0;id"), ("$(id)", "0")):
            self.assertEqual(self.script(*a).returncode, 2)

    def test_index_hors_table(self):
        self.assertEqual(self.script("repondre", "9").returncode, 3)

    def test_cartes_portent_port(self):
        self.assertTrue(all(c["ttyd"] == visite.TTYD_PORT for c in visite.cartes()))

    def test_sans_jeton_pas_d_url(self):
        ancien, terminal.JETON = terminal.JETON, None
        try:
            self.assertIsNone(terminal.url("repondre"))
            self.assertTrue(all(c["terminal"] is None for c in visite.cartes()))
        finally:
            terminal.JETON = ancien

    def test_url_porte_jeton(self):
        ancien, terminal.JETON = terminal.JETON, "abc"
        try:
            self.assertEqual(terminal.url("repondre", 1), "http://127.0.0.1:%d/abc/?arg=repondre&arg=1" % terminal.PORT)
        finally:
            terminal.JETON = ancien


if __name__ == "__main__":
    unittest.main()
