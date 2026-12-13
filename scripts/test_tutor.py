import unittest
from tutor import assignment_valid, recurring
class TutorTests(unittest.TestCase):
    def test_original(self):
        self.assertTrue(assignment_valid(dict(id="x",objective="G04",prompt="Ergänzen",origin="original")))
    def test_unverified_book(self):
        self.assertFalse(assignment_valid(dict(id="x",objective="G04",prompt="Ergänzen",origin="textbook")))
    def test_verified_book(self):
        self.assertTrue(assignment_valid(dict(id="x",objective="G04",prompt="synthetic",origin="textbook",page_inspected=True,isbn="synthetic",page="1",exercise="1",evidence="fixture",key_status="unavailable")))
    def test_recurrence(self):
        e=dict(topic="G04",confirmed=True,independent=True,status="error",assignment_id="a")
        self.assertEqual(recurring([e,dict(e,assignment_id="b")]),["G04"])
        self.assertEqual(recurring([e,e]),[])
        self.assertEqual(recurring([e,dict(e,assignment_id="b",confirmed=False)]),[])
        self.assertEqual(recurring([e,dict(e,assignment_id="b",independent=False)]),[])
