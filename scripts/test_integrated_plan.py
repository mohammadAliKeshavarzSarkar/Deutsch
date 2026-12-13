import json
import unittest
from pathlib import Path
from retention_bridge import merge_due_evidence, integrated_plan

class IntegratedPlanTests(unittest.TestCase):
    def test_merge(self):
        p={"V03":{"reviewed":True,"correct":2,"total":5,"overdue":99},
           "V06":{"reviewed":True,"overdue":7}}
        d={"V03":{"reviewed":True,"overdue":2}}
        result=merge_due_evidence(p,d)
        self.assertEqual(result["V03"],{"reviewed":True,"correct":2,"total":5,"overdue":2})
        self.assertNotIn("overdue",result["V06"])
        self.assertEqual(p["V03"]["overdue"],99)

    def test_unreviewed(self):
        self.assertEqual(merge_due_evidence({"V03":{"reviewed":1,"correct":0,"total":5}},
                         {"V03":{"reviewed":True,"overdue":1}}),
                         {"V03":{"reviewed":True,"overdue":1}})

    def test_real_plan(self):
        root=Path(__file__).resolve().parents[1]/"textbooks/chapter-mappings"
        g=json.loads((root/"grammar-catalogue.json").read_text(encoding="utf-8"))
        v=json.loads((root/"vocabulary-catalogue.json").read_text(encoding="utf-8"))
        records=[dict(id="a",kind="vocabulary",module="V03",reviewed=True,due="2026-12-17")]
        p=integrated_plan(480,records,"2026-12-17",g,v,
                          {"writing":{"reviewed":True,"correct":0,"total":5}},
                          {},{"V03":{"reviewed":True,"correct":0,"total":5}})
        self.assertTrue(p["vocabulary_candidates"])
        self.assertEqual(p["vocabulary_candidates"][0]["priority"],11)
        self.assertEqual(p["textbook_assignments"],[])
        self.assertEqual(sum(p["remaining_allocation"].values())+
                         p["grammar_reserved_minutes"]+p["vocabulary_reserved_minutes"],480)
