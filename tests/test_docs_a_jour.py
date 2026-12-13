"""La documentation suit le code : outils/verifier_docs.py doit sortir avec le code 0."""
import subprocess
import sys
import unittest
from pathlib import Path

R = Path(__file__).resolve().parent.parent


class TestDocsAJour(unittest.TestCase):
    def test_verifier_docs(self):
        r = subprocess.run([sys.executable, str(R / "outils/verifier_docs.py")], cwd=R, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
