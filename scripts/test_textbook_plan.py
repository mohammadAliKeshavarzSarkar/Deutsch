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
