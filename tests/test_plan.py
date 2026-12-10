import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rag import plan


def _r(rel, texte, cos=0.8):
    return {"collection": "c", "relatif": rel, "page": 1, "texte": texte, "cosinus": cos}


ENTETES = {"odoo.pdf": {"systeme": "Odoo", "debut": "2025-01-01", "fin": "2027-03-31"},
           "nks.pdf": {"systeme": "NKS", "debut": "2027-04-01", "fin": None}, "tous.docx": None}


class TestPlan(unittest.TestCase):
    def test_version_avant_bascule(self):
        res = plan.filtrer_version([_r("odoo.pdf", "a"), _r("nks.pdf", "b")], "2026-12-10", lambda c, r: ENTETES[r])
        self.assertEqual([r["relatif"] for r in res], ["odoo.pdf"])

    def test_version_apres_bascule(self):
        res = plan.filtrer_version([_r("odoo.pdf", "a"), _r("nks.pdf", "b")], "2027-04-15", lambda c, r: ENTETES[r])
        self.assertEqual([r["relatif"] for r in res], ["nks.pdf"])

    def test_sans_entete_toujours_garde(self):
        self.assertEqual(len(plan.filtrer_version([_r("tous.docx", "a")], "2030-01-01", lambda c, r: None)), 1)

    def test_regex_entete(self):
        m = plan._ENTETE.search("System: Odoo | Effective: 2025-01-01 to 2027-03-31 | Owner: Finance")
        self.assertEqual((m.group(1), m.group(2), m.group(3)), ("Odoo", "2025-01-01", "2027-03-31"))
        m = plan._ENTETE.search("Système : Les deux | En vigueur : 2025-06-01 | Responsable")
        self.assertEqual((m.group(1), m.group(2), m.group(3)), ("Les deux", "2025-06-01", None))

    def test_clarification_province(self):
        res = [_r("a.pdf", "Step 5. Collect tax forms. Varies by province: Quebec employees ... Ontario employees ...")]
        self.assertIn("province", plan.clarification("Which tax forms does a new hire fill?", res))
        self.assertIsNone(plan.clarification("Which tax forms does a new hire fill in Ontario?", res))
        self.assertIn("Québec ou Ontario", plan.clarification("Comment remplir les formulaires d'impôt d'un nouvel employé ?", res))

    def test_date_dans_question(self):
        self.assertEqual(plan.date_question("How do I close the till on 2027-04-15?"), "2027-04-15")
        self.assertEqual(plan.date_question("close the till", "2026-01-02"), "2026-01-02")

    def test_refus_sous_seuil(self):
        rep = plan.construire("pizza?", [_r("a.pdf", "x", cos=0.1)], {"seuil_refus": 0.45}, "2026-12-10")
        self.assertTrue(rep["refus"])


if __name__ == "__main__":
    unittest.main()
