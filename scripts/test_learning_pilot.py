import unittest
from learning_pilot import run

class LearningPilotTests(unittest.TestCase):
    def test_cycle(self):
        p=run()
        self.assertTrue(p["synthetic"])
        self.assertTrue(p["original_assignment_valid"])
        self.assertEqual(p["exported_notes"],1)
        self.assertGreater(p["due_after"],p["due_before"])
        self.assertNotEqual(p["state_after"],"gefestigt")
        self.assertEqual(p["before"]["vocabulary_candidates"][0]["priority"],11)
        self.assertEqual(p["after"]["vocabulary_candidates"][0]["priority"],10)
        for plan in (p["before"],p["after"]):
            self.assertEqual(plan["textbook_assignments"],[])
            self.assertEqual(sum(plan["remaining_allocation"].values())+
                plan["grammar_reserved_minutes"]+plan["vocabulary_reserved_minutes"],480)
