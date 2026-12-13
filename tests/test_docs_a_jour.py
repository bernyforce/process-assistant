"""La documentation suit le code : outils/verifier_docs.py sort en 0 sur le dépôt, et en non nul si un code est plus récent que sa fiche."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

R = Path(__file__).resolve().parent.parent


class TestDocsAJour(unittest.TestCase):
    def test_verifier_docs(self):
        r = subprocess.run([sys.executable, str(R / "outils/verifier_docs.py")], cwd=R, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_code_commite_apres_sa_fiche(self):
        """Dépôt git temporaire : la fiche est commitée, puis le code qu'elle cite ; le contrôle doit échouer."""
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "outils").mkdir()
            (d / "docs/phases").mkdir(parents=True)
            shutil.copy(R / "outils/verifier_docs.py", d / "outils/verifier_docs.py")
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}

            def git(*a, date):
                e = {**env, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
                subprocess.run(["git", *a], cwd=d, env=e, check=True, capture_output=True)

            git("init", "-q", date="2026-01-01T00:00:00")
            (d / "docs/index.md").write_text("Cite `outils/verifier_docs.py` et `rag/a.py`.\n")
            (d / "rag").mkdir()
            (d / "rag/a.py").write_text("x = 1\n")
            git("add", ".", date="2026-01-01T00:00:00")
            git("commit", "-q", "-m", "un", date="2026-01-01T00:00:00")
            ok = subprocess.run([sys.executable, "outils/verifier_docs.py"], cwd=d, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout)
            (d / "rag/a.py").write_text("x = 2\n")
            git("commit", "-q", "-am", "deux", date="2026-01-02T00:00:00")
            r = subprocess.run([sys.executable, "outils/verifier_docs.py"], cwd=d, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0, r.stdout)
            self.assertIn("fiche plus ancienne que le code : docs/index.md < rag/a.py", r.stdout)


if __name__ == "__main__":
    unittest.main()
