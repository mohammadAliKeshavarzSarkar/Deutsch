import unittest, io
from retention import review
from anki_export import export_notes
from competence import accuracy
class RepairTests(unittest.TestCase):
    def test_same_day(self):
        r=review({"stage":2,"streak":0,"delayed_transfer_verified":True},"good","2026-12-16")
        self.assertEqual(review(r,"easy","2026-12-16"),r)
    def test_chronology(self):
        with self.assertRaises(ValueError): review({"last_review":"2026-12-17"},"good","2026-12-16")
    def test_atomic_export(self):
        s=io.StringIO()
        n=dict(id="a",front="x",back="y",tags="",origin="original")
        with self.assertRaises(ValueError): export_notes([n,n],s)
        self.assertEqual(s.getvalue(),"")
    def test_rights_boolean(self):
        with self.assertRaises(ValueError): export_notes([dict(id="a",origin="external",export_rights_verified="yes")],io.StringIO())
    def test_key_boolean(self):
        self.assertIsNone(accuracy(1,1,"yes"))
