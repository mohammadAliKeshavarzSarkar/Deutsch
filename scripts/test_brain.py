import unittest
from pathlib import Path
from brain import decide, ROUTES

def study(**kw):
    req=dict(intent="study",minutes=60,today="2026-12-17",
             window_start="2026-12-16",session_id="synthetic")
    req.update(kw)
    return req

def snapshot(**kw):
    s=dict(complete=True,errors=[],records=[],attempts=[])
    s.update(kw)
    return s

class BrainTests(unittest.TestCase):
    def test_routes_exist(self):
        root=Path(__file__).resolve().parents[1]/"skills"
        for skills in ROUTES.values():
            for skill in skills:
                self.assertTrue((root/skill/"SKILL.md").is_file(),skill)

    def test_missing_intent_and_input(self):
        self.assertEqual(decide({})["action"],"clarify_intent")
        self.assertEqual(decide({"intent":"study"})["action"],"request_input")
        self.assertEqual(decide({"intent":"correct","assignment_id":"a"})["missing"],["submission"])

    def test_missing_vs_empty_memory(self):
        self.assertEqual(decide(study())["action"],"load_snapshot")
        self.assertEqual(decide(study(),snapshot(complete=1))["action"],"load_snapshot")
        self.assertEqual(decide(study(),snapshot())["action"],"diagnostic")

    def test_source_gate(self):
        for intent in ("textbook","media"):
            p=decide(dict(intent=intent,resource_id="candidate",objective="G04",
                          source_access_verified=True))
            self.assertEqual(p["action"],"verify_source")
            self.assertIs(p["source_access_verified"],False)
            self.assertIsNone(p["plan"])

    def test_handoff(self):
        p=decide(dict(intent="correct",assignment_id="a",submission="synthetic"))
        self.assertEqual(p["action"],"tutor_handoff")
        self.assertNotIn("submission",p)
        self.assertIsNone(p["plan"])

    def test_advisory_plan(self):
        s=snapshot(records=[dict(id="word",kind="vocabulary",module="V04",
                                reviewed=True,due="2026-12-17")])
        p=decide(study(),s)
        self.assertEqual(p["action"],"advisory_plan")
        self.assertEqual(sum(p["plan"]["allocation"].values()),60)
        self.assertEqual(p["plan"]["textbook_assignments"],[])
        self.assertIsNone(p["plan"]["progress"]["official_score"])

    def test_invalid(self):
        for req in (study(minutes=True),study(minutes=-1),
                    study(window_start="2026-12-18"),study(session_id=42),
                    dict(intent="assess",competency="unknown")):
            with self.subTest(req=req), self.assertRaises(ValueError):
                decide(req,snapshot())

    def test_unreviewed_vs_reviewed_evidence(self):
        s=snapshot(records=[dict(id="word",kind="vocabulary",module="V04",reviewed=False)])
        self.assertEqual(decide(study(),s)["action"],"diagnostic")
        s=snapshot(skill_evidence={"grammar":{"reviewed":True,"correct":1,"total":4}})
        self.assertEqual(decide(study(),s)["action"],"advisory_plan")
