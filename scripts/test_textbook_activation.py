import unittest
from textbook_activation import activate
from tutor import textbook_score_ready

class ActivationTests(unittest.TestCase):
    def setUp(self):
        self.catalogue={"chapters":[dict(id="GA-001",proposed_exercises="2")]}
        self.review=dict(chapter_id="GA-001",reviewed=True,objective="word order",
            prompt="Complete the reviewed exercise",isbn="9783061229658",
            edition="synthetic test edition",page="11",exercise="2",evidence="synthetic fixture",
            page_inspected=True,edition_confirmed=True,authorized_access=True,key_status="unavailable")
    def test_activation_without_scoring(self):
        a=activate(self.catalogue,"GA-001",self.review)
        self.assertFalse(textbook_score_ready(a))
    def test_missing_access(self):
        self.review["authorized_access"]=False
        with self.assertRaises(ValueError):
            activate(self.catalogue,"GA-001",self.review)
    def test_key_gate(self):
        self.review["key_status"]="publisher_verified"
        with self.assertRaises(ValueError):
            activate(self.catalogue,"GA-001",self.review)
        self.review.update(key_inspected=True,key_locator="synthetic locator")
        self.assertTrue(textbook_score_ready(activate(self.catalogue,"GA-001",self.review)))
    def test_wrong_selection(self):
        self.review["exercise"]="3"
        with self.assertRaises(ValueError):
            activate(self.catalogue,"GA-001",self.review)
