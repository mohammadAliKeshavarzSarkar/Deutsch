import unittest
from correction import correction_report
from learning_cycle import next_cycle
from retention import review

def synthetic_errors():
    annotation=dict(start=0,end=7,original="mit die",replacement="mit den",
                    status="error",topic="Rektion",confirmed=True,
                    explanation="Mit verlangt den Dativ.")
    return [e for ident in ("a","b") for e in correction_report(
        ident,"mit die Daten",[annotation],True)["error_evidence"]]

def run(minutes=480,**changes):
    data=dict(errors=synthetic_errors(),records=[
        dict(id="word",kind="vocabulary",module="V04",reviewed=True,due="2026-12-17")],
        attempts=[dict(id="r1",task="L01",mode="original",date="2026-12-16",
                       independent=True,timed=True,evidence_reviewed=True,
                       key_verified=True,correct=3,total=4,evidence_ref="synthetic")],
        limit=0)
    data.update(changes)
    return next_cycle(minutes,"2026-12-17","2026-12-16","synthetic",**data)

class LearningCycleTests(unittest.TestCase):
    def assert_budget(self,p):
        for skill,allocated in p["allocation"].items():
            used=p["inspection_minutes"].get(skill,0)
            used+=sum(x["minutes"] for x in p["due_reviews"].get(skill,[]))
            used+=sum(x["minutes"] for x in p["tasks"]
                      if (skill=="grammar" and x["objective"].startswith("G"))
                      or (skill=="vocabulary" and x["objective"].startswith("V")))
            self.assertEqual(used+p["remaining_allocation"][skill],allocated)
        self.assertEqual(sum(p["allocation"].values()),p["budget_minutes"])
        self.assertEqual(p["textbook_assignments"],[])

    def test_end_to_end(self):
        p=run()
        self.assertEqual({t["objective"] for t in p["tasks"]},{"G03","G04","G18","V04"})
        self.assertEqual(p["due_reviews"]["vocabulary"][0]["id"],"word")
        self.assertEqual(p["progress"]["reports"]["original"]["reading"]["coverage"]["covered"],1)
        self.assertIsNone(p["progress"]["official_score"])
        self.assertEqual(set(p["review_keys"]),{t["id"] for t in p["tasks"]})
        self.assert_budget(p)

    def test_candidate_budget(self):
        p=run(limit=3)
        self.assertTrue(p["grammar_candidates"])
        self.assert_budget(p)

    def test_small_and_empty(self):
        for minutes in (0,1,6,30):
            p=run(minutes)
            self.assert_budget(p)
            self.assertTrue(all(v>=0 for v in p["remaining_allocation"].values()))
        self.assertEqual(run(errors=[],records=[],attempts=[])["tasks"],[])

    def test_review_completion(self):
        record=review(dict(id="word",kind="vocabulary",module="V04",reviewed=True),
                      "good","2026-12-17")
        self.assertEqual(run(records=[record])["due_reviews"]["vocabulary"],[])

    def test_invalid(self):
        for changes in (dict(mode="unknown"),dict(records=[
            dict(id="word",kind="vocabulary",module="V04",reviewed=True,
                 due="2026-12-20",last_review="2026-12-18")]),
            dict(attempts=[dict(date="2026-12-18")])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                run(**changes)
