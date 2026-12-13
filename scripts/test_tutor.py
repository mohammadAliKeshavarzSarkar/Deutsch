import unittest
from tutor import assignment_valid, recurring, textbook_score_ready
class TutorTests(unittest.TestCase):
    def test_original(self):
        self.assertTrue(assignment_valid(dict(id="x",objective="G04",prompt="Ergänzen",origin="original")))
    def test_unverified_book(self):
        self.assertFalse(assignment_valid(dict(id="x",objective="G04",prompt="Ergänzen",origin="textbook")))
    def test_verified_book(self):
        self.assertTrue(assignment_valid(dict(id="x",objective="G04",prompt="synthetic",origin="textbook",page_inspected=True,isbn="9783061229658",edition="fixture",edition_confirmed=True,authorized_access=True,page="1",exercise="1",evidence="fixture",key_status="unavailable")))
    def test_recurrence(self):
        e=dict(topic="G04",confirmed=True,independent=True,status="error",assignment_id="a")
        self.assertEqual(recurring([e,dict(e,assignment_id="b")]),["G04"])
        self.assertEqual(recurring([e,e]),[])
        self.assertEqual(recurring([e,dict(e,assignment_id="b",confirmed=False)]),[])
        self.assertEqual(recurring([e,dict(e,assignment_id="b",independent=False)]),[])

    def test_textbook_gates(self):
        a=dict(id="x",objective="G04",prompt="synthetic fixture",origin="textbook",isbn="9783061229658",edition="fixture",edition_confirmed=True,authorized_access=True,page_inspected=True,page="1",exercise="1",evidence="fixture",key_status="unavailable")
        self.assertTrue(assignment_valid(a))
        self.assertFalse(textbook_score_ready(a))
        for change in (dict(isbn="9783061229659"),dict(edition_confirmed=False),dict(authorized_access="yes"),dict(page_inspected=1),dict(key_status="invented"),dict(page=" ")):
            self.assertFalse(assignment_valid(dict(a,**change)))
        b=dict(a,key_status="publisher_verified",key_inspected=True,key_locator="fixture")
        self.assertTrue(textbook_score_ready(b))
        self.assertFalse(textbook_score_ready(dict(b,key_inspected=False)))
        self.assertFalse(textbook_score_ready(dict(b,key_locator="")))
