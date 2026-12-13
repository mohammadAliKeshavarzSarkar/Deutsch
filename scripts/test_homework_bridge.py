import unittest
import json
from pathlib import Path
from homework_bridge import error_evidence, merge_error_evidence, homework_plan

def err(assignment,topic="Rektion",**kw):
    e=dict(assignment_id=assignment,topic=topic,confirmed=True,independent=True,status="error")
    e.update(kw)
    return e

class HomeworkBridgeTests(unittest.TestCase):
    def test_recurrence(self):
        e=error_evidence([err("a"),err("b"),err("b")])
        self.assertEqual(e["recurring_codes"],["Rektion"])
        self.assertEqual(set(e["grammar_evidence"]),{"G03","G04","G18"})
        self.assertEqual(e["vocabulary_evidence"]["V04"]["recurring_errors"],1)
        self.assertEqual(e["skill_evidence"]["grammar"]["recurring_errors"],1)

    def test_exclusions(self):
        self.assertEqual(error_evidence([err("a"),err("a"),err("b",confirmed=1),
            err("c",independent=False),err("d",status="corrected")])["recurring_codes"],[])

    def test_invalid(self):
        for e in (err("a","unknown"),err("")):
            with self.assertRaises(ValueError): error_evidence([e])

    def test_merge(self):
        p={"G03":{"reviewed":True,"correct":2,"total":5,"recurring_errors":9}}
        self.assertEqual(merge_error_evidence(p,{}),{"G03":{"reviewed":True,"correct":2,"total":5}})
        self.assertEqual(p["G03"]["recurring_errors"],9)

    def test_integrated(self):
        root=Path(__file__).resolve().parents[1]/"textbooks/chapter-mappings"
        g=json.loads((root/"grammar-catalogue.json").read_text(encoding="utf-8"))
        v=json.loads((root/"vocabulary-catalogue.json").read_text(encoding="utf-8"))
        p=homework_plan(480,[],"2026-12-17",g,v,{}, {}, {},[err("a"),err("b")])
        self.assertTrue(p["textbook_candidates"])
        self.assertEqual(p["textbook_assignments"],[])
        self.assertEqual(sum(p["remaining_allocation"].values())+
            p["grammar_reserved_minutes"]+p["vocabulary_reserved_minutes"],480)
