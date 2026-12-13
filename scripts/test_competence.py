import unittest
from competence import coverage, accuracy
class CompetenceTests(unittest.TestCase):
    def test_coverage(self):
        r=dict(task="L01",independent=True,timed=True,evidence_reviewed=True)
        self.assertEqual(coverage([r,r,dict(r,task="L02",independent=False)],["L01","L02"]),dict(covered=1,total=2,missing=["L02"]))
    def test_unreviewed(self):
        self.assertEqual(coverage([dict(task="H01",independent=True,timed=True)],["H01"])["covered"],0)
    def test_accuracy(self):
        self.assertEqual(accuracy(3,4,True),.75)
        self.assertIsNone(accuracy(3,4,False))
        with self.assertRaises(ValueError): accuracy(5,4,True)
