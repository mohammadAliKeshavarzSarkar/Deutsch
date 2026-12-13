import unittest
from progress import progress, coverage_priorities
from curriculum import adaptive_allocate

def attempt(ident="a",task="L01",**changes):
    r=dict(id=ident,task=task,mode="original",date="2026-12-17",
           independent=True,timed=True,evidence_reviewed=True,
           key_verified=True,correct=3,total=4,evidence_ref="synthetic-key")
    r.update(changes)
    return r

def report(rows):
    return progress(rows,"2026-12-16","2026-12-23")

class ProgressTests(unittest.TestCase):
    def test_empty(self):
        p=report([])
        self.assertIsNone(p["official_score"])
        self.assertEqual([x["coverage"]["total"] for x in p["reports"]["original"].values()],[7,7,2,7])
        self.assertEqual(sum(x["measured_tasks"] for x in p["reports"]["original"].values()),0)

    def test_latest_and_modes(self):
        p=report([attempt(),attempt("b",date="2026-12-18",correct=4),
                  attempt("c",mode="official_practice",correct=1),
                  attempt("d","L02",date="2026-12-24")])
        self.assertEqual(p["reports"]["original"]["reading"]["measurements"]["L01"]["accuracy"],1)
        self.assertEqual(p["reports"]["official_practice"]["reading"]["measurements"]["L01"]["accuracy"],.25)
        self.assertEqual(p["reports"]["original"]["reading"]["coverage"]["covered"],1)

    def test_exclusions(self):
        p=report([attempt(independent=False),attempt("b","L02",evidence_reviewed=1),
                  attempt("c","H01"),attempt("d","S01"),
                  attempt("e","L03",key_verified=False)])
        o=p["reports"]["original"]
        self.assertEqual(o["reading"]["coverage"]["covered"],1)
        self.assertEqual(o["reading"]["measured_tasks"],0)
        self.assertEqual(o["listening"]["coverage"]["covered"],0)
        self.assertEqual(o["speaking"]["coverage"]["covered"],0)

    def test_rubric(self):
        p=report([attempt(task="S01",audio_reviewed=True,rubric={
            "fluency":{"score":2,"evidence":"synthetic observation"},"grammar":None})])
        self.assertEqual(p["reports"]["original"]["speaking"]["measurements"],{"S01":{"fluency":2}})

    def test_invalid_measurements(self):
        for row in (attempt(correct=5),attempt(evidence_ref=""),
                    attempt(task="W01",rubric={"fluency":{"score":2,"evidence":"x"}}),
                    attempt(task="W01",rubric={"grammar":{"score":True,"evidence":"x"}}),
                    attempt(task="W01",rubric={"grammar":{"score":2,"evidence":""}})):
            with self.subTest(row=row), self.assertRaises(ValueError): report([row])

    def test_duplicates(self):
        for rows in ([attempt(),attempt()], [attempt(),attempt("b",date="2026-12-18"),attempt("c")]):
            with self.assertRaises(ValueError): report(rows)

    def test_curriculum_bridge(self):
        e=coverage_priorities(report([attempt()]))
        self.assertEqual(e["reading"]["missing_tasks"],6)
        self.assertEqual(e["listening"]["missing_tasks"],7)
        self.assertEqual(sum(adaptive_allocate(480,e).values()),480)
