import unittest
from tutor import assignment_valid, recurring
from retention import review, queue
from competence import coverage, accuracy
from curriculum import sessions, allocate
class IntegrationTests(unittest.TestCase):
    def test_learning_cycle(self):
        a=dict(id="a",objective="G04",prompt="Ergänzen",origin="original")
        self.assertTrue(assignment_valid(a))
        e=dict(topic="G04",confirmed=True,independent=True,status="error",assignment_id="a")
        self.assertEqual(recurring([e,dict(e,assignment_id="b")]),["G04"])
        r=review(dict(id="G04",kind="grammar"),"again","2026-12-16")
        self.assertEqual(queue([r],"2026-12-17",1),[r])
        r=review(r,"good","2026-12-17")
        self.assertNotEqual(r["state"],"gefestigt")
        self.assertEqual(coverage([dict(task="L01",independent=True,timed=True,evidence_reviewed=True)],["L01","H01"])["missing"],["H01"])
        self.assertIsNone(accuracy(1,1,False))
        s=sessions("2026-12-16","2026-12-20",{2:60,3:180,4:180,5:60})
        self.assertEqual(sum(allocate(sum(m for _,m in s),{"grammar":30,"listening":30,"other":40}).values()),480)
