import unittest, io
from retention import review, queue
from anki_export import export_notes
class Tests(unittest.TestCase):
    def test_first(self):
        self.assertEqual(review({}, "good","2026-12-16")["due"],"2026-12-17")
    def test_weekend(self):
        self.assertEqual(review({}, "good","2026-12-19")["due"],"2026-12-23")
    def test_lapse(self):
        r=review({"stage":4,"prior_learning":True,"delayed_transfer_verified":True},"again","2026-12-16")
        self.assertEqual((r["stage"],r["state"],r["delayed_transfer_verified"]),(0,"vergessen",False))
    def test_no_false_mastery(self):
        self.assertEqual(review({"stage":3,"streak":5},"easy","2026-12-16")["state"],"aktiv")
    def test_queue(self):
        self.assertEqual(queue([{"id":"a","due":"2026-12-16"},{"id":"b","due":"2026-12-17"}],"2026-12-16",1)[0]["id"],"a")
    def test_export(self):
        s=io.StringIO()
        export_notes([{"id":"V01-001","front":"Was bedeutet Voraussetzung?","back":"Bedingung","tags":"V01","origin":"original"}],s)
        self.assertIn("V01-001\tWas bedeutet Voraussetzung?\tBedingung\tV01",s.getvalue())
    def test_rights(self):
        with self.assertRaises(ValueError): export_notes([{"id":"x","origin":"external"}],io.StringIO())
    def test_invalid(self):
        with self.assertRaises(ValueError): review({}, "bad","2026-12-16")
if __name__=="__main__": unittest.main()
