import json
import unittest
from pathlib import Path
from curriculum import combined_textbook_plan

ROOT = Path(__file__).resolve().parents[1]/"textbooks/chapter-mappings"

class CombinedPlanTests(unittest.TestCase):
    def setUp(self):
        self.g = json.loads((ROOT/"grammar-catalogue.json").read_text(encoding="utf-8"))
        self.v = json.loads((ROOT/"vocabulary-catalogue.json").read_text(encoding="utf-8"))

    def plan(self, minutes, limit=3):
        return combined_textbook_plan(minutes, {},
            {"G01":{"reviewed":True,"overdue":5}},
            {"V03":{"reviewed":True,"overdue":5}}, self.g, self.v, limit)

    def test_conservation(self):
        p = self.plan(480)
        self.assertTrue(p["vocabulary_candidates"])
        self.assertEqual(sum(p["allocation"].values()),480)
        self.assertEqual(sum(p["remaining_allocation"].values())+
            p["grammar_reserved_minutes"]+p["vocabulary_reserved_minutes"],480)
        self.assertTrue(all(v>=0 for v in p["remaining_allocation"].values()))
        self.assertEqual(p["textbook_assignments"],[])
        self.assertTrue(all(c["runtime_ready"] is False for c in p["vocabulary_candidates"]))
        for k in ("reading","writing","listening","speaking"):
            self.assertEqual(p["allocation"][k],p["remaining_allocation"][k])

    def test_small_budget(self):
        p=self.plan(10)
        self.assertEqual(p["vocabulary_candidates"],[])
        self.assertEqual(p["remaining_allocation"],p["allocation"])

    def test_limit(self):
        p=self.plan(480,0)
        self.assertEqual(p["vocabulary_candidates"],[])
        self.assertEqual(p["textbook_candidates"],[])
        self.assertEqual(p["remaining_allocation"],p["allocation"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.plan(-1)

if __name__ == "__main__":
    unittest.main()
