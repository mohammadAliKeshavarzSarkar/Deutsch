import unittest
from practice_engine import practice_plan

def errors():
    return [dict(topic="Rektion",assignment_id=a,confirmed=True,independent=True,status="error") for a in ("a","b")]

class PracticeEngineTests(unittest.TestCase):
    def test_selection(self):
        p=practice_plan(errors(),20,"s1")
        self.assertEqual([t["objective"] for t in p["tasks"]],["G03","G04","G18","V04"])
        self.assertEqual(p["remaining_minutes"],0)
        self.assertEqual(len(p["review_keys"]),4)
        self.assertTrue(all("answer" not in t and "model_answer" not in t for t in p["tasks"]))
        self.assertTrue(all(t["origin"]=="original" for t in p["tasks"]))

    def test_budget(self):
        p=practice_plan(errors(),7,"s2")
        self.assertEqual(len(p["tasks"]),1)
        self.assertEqual(p["remaining_minutes"],2)

    def test_no_evidence(self):
        self.assertEqual(practice_plan(errors()[:1],20,"s3")["tasks"],[])

    def test_invalid(self):
        for m,s in ((-1,"s"),(True,"s"),(5,"")):
            with self.assertRaises(ValueError): practice_plan(errors(),m,s)
