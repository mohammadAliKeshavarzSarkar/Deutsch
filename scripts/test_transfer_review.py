import unittest
from retention import review, transfer_review

class TransferTests(unittest.TestCase):
    def setUp(self):
        self.record=dict(id="word",module="V04",reviewed=True,stage=2,streak=2,
                         last_review="2026-12-17",due="2026-12-24")
        self.initial=dict(item_id="word",module="V04",assignment_id="a",context="Studium",
                          date="2026-12-17",reviewed=True,independent=True,unaided=True,correct=True)
        self.transfer=dict(self.initial,assignment_id="b",context="Forschung",
                           date="2026-12-24",novel_context_verified=True)

    def test_verified_transfer(self):
        result=transfer_review(self.record,self.initial,self.transfer,"2026-12-24")
        self.assertEqual(result["state"],"gefestigt")
        self.assertIs(result["delayed_transfer_verified"],True)
        self.assertGreater(result["due"],"2026-12-24")
        self.assertNotIn("state",self.record)

    def test_bare_flag(self):
        r=review(dict(self.record,delayed_transfer_verified=True),"easy","2026-12-24")
        self.assertEqual(r["state"],"aktiv")
        self.assertIs(r["delayed_transfer_verified"],False)

    def test_unqualified_transfer(self):
        for change in (dict(correct=False),dict(reviewed=1),dict(independent=False),
                       dict(unaided=False),dict(novel_context_verified=False),
                       dict(assignment_id="a"),dict(context=" studium "),
                       dict(item_id="other"),dict(module="G04")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                transfer_review(self.record,self.initial,dict(self.transfer,**change),"2026-12-24")

    def test_timing(self):
        with self.assertRaises(ValueError):
            transfer_review(self.record,dict(self.initial,date="2026-12-20"),self.transfer,"2026-12-24")
        with self.assertRaises(ValueError):
            transfer_review(dict(self.record,due="2026-12-25"),self.initial,self.transfer,"2026-12-24")

    def test_replay_and_lapse(self):
        result=transfer_review(self.record,self.initial,self.transfer,"2026-12-24")
        with self.assertRaises(ValueError):
            transfer_review(result,self.initial,self.transfer,"2026-12-24")
        self.assertEqual(review(result,"again","2026-12-25")["state"],"vergessen")

    def test_insufficient_streak(self):
        r=transfer_review(dict(self.record,stage=0,streak=0),self.initial,self.transfer,"2026-12-24")
        self.assertEqual(r["state"],"aktiv")
        self.assertIs(r["delayed_transfer_verified"],False)
