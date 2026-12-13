import json
import unittest
from pathlib import Path
from retention import review
from retention_bridge import due_evidence, retention_plan

class RetentionBridgeTests(unittest.TestCase):
    def record(self, **changes):
        r=dict(id="word1",kind="vocabulary",module="V03",reviewed=True,due="2026-12-17")
        r.update(changes)
        return r

    def evidence(self, records):
        return due_evidence(records,"2026-12-17",["G01"],["V03","V12"])

    def test_due_and_future(self):
        e=self.evidence([self.record(),self.record(id="word2",due="2026-12-18"),
                         self.record(id="word3",reviewed=1)])
        self.assertEqual(e["vocabulary_evidence"],{"V03":{"reviewed":True,"overdue":1}})
        self.assertEqual(e["grammar_evidence"],{})

    def test_duplicate_and_unknown(self):
        for records in ([self.record(),self.record()],
                        [self.record(module="V99")]):
            with self.assertRaises(ValueError):
                self.evidence(records)

    def test_review_cycle(self):
        r=review(self.record(),"again","2026-12-16")
        self.assertEqual(r["due"],"2026-12-17")
        self.assertEqual(self.evidence([r])["skill_evidence"]["vocabulary"]["overdue"],1)
        r=review(r,"good","2026-12-17")
        self.assertEqual(self.evidence([r])["skill_evidence"],{})

    def test_real_plan(self):
        root=Path(__file__).resolve().parents[1]/"textbooks/chapter-mappings"
        g=json.loads((root/"grammar-catalogue.json").read_text(encoding="utf-8"))
        v=json.loads((root/"vocabulary-catalogue.json").read_text(encoding="utf-8"))
        p=retention_plan(480,[self.record()],"2026-12-17",g,v)
        self.assertTrue(p["vocabulary_candidates"])
        self.assertEqual(p["textbook_assignments"],[])
        self.assertEqual(sum(p["remaining_allocation"].values())+
                         p["grammar_reserved_minutes"]+p["vocabulary_reserved_minutes"],480)

if __name__=="__main__":
    unittest.main()
