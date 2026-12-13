import unittest
from curriculum import textbook_plan

class TextbookPlanTests(unittest.TestCase):
    def test_budget_and_safety(self):
        catalogue={"chapters":[dict(id="GA-001",chapter=1,grammar_modules=["G07"],proposed_exercises="2")]}
        result=textbook_plan(480,{},{"G07":{"reviewed":True,"overdue":2}},catalogue)
        self.assertEqual(sum(result["allocation"].values()),480)
        self.assertEqual(len(result["textbook_candidates"]),1)
        self.assertEqual(result["grammar_reserved_minutes"],60)
        self.assertEqual(result["grammar_remaining_minutes"]+60,result["allocation"]["grammar"])
        self.assertEqual(result["textbook_assignments"],[])
    def test_small_budget(self):
        catalogue={"chapters":[dict(id="GA-001",chapter=1,grammar_modules=["G07"],proposed_exercises="2")]}
        result=textbook_plan(30,{},{"G07":{"reviewed":True,"overdue":2}},catalogue)
        self.assertEqual(result["textbook_candidates"],[])
        self.assertEqual(result["grammar_reserved_minutes"],0)

    def test_real_catalogue_advisory_only(self):
        import json
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]
        catalogue=json.loads((root/"textbooks/chapter-mappings/grammar-catalogue.json").read_text(encoding="utf-8"))
        result=textbook_plan(480,{},{"G12":{"reviewed":True,"overdue":3}},catalogue)
        self.assertTrue(result["textbook_candidates"])
        self.assertLessEqual(result["grammar_reserved_minutes"],result["allocation"]["grammar"])
        self.assertTrue(all("G12" in c["matched_modules"] and c["runtime_ready"] is False for c in result["textbook_candidates"]))
        self.assertEqual(result["textbook_assignments"],[])
