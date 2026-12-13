import io
import unittest
from anki_export import export_due_notes

class DueExportTests(unittest.TestCase):
    def note(self, id="a", **changes):
        n=dict(id=id,front="die Erkenntnis",back="insight",tags="V03",origin="original")
        n.update(changes)
        return n

    def record(self, id="a", **changes):
        r=dict(id=id,kind="vocabulary",reviewed=True,due="2026-12-17",stage=2)
        r.update(changes)
        return r

    def test_filter(self):
        s=io.StringIO()
        records=[self.record(),self.record("b",due="2026-12-18"),
                 self.record("c",reviewed=1),self.record("d",kind="grammar"),
                 self.record("missing")]
        self.assertEqual(export_due_notes([self.note(i) for i in "abcd"],records,"2026-12-17",s),1)
        self.assertIn("a\tdie Erkenntnis",s.getvalue())
        self.assertNotIn("2026-12-17",s.getvalue())

    def test_rights_atomic(self):
        s=io.StringIO()
        with self.assertRaises(ValueError):
            export_due_notes([self.note(),self.note("b",origin="textbook")],
                             [self.record(),self.record("b")],"2026-12-17",s)
        self.assertEqual(s.getvalue(),"")

    def test_limit_order(self):
        s=io.StringIO()
        self.assertEqual(export_due_notes([self.note(),self.note("b")],
                         [self.record(),self.record("b",due="2026-12-16")],
                         "2026-12-17",s,1),1)
        self.assertIn("b\tdie Erkenntnis",s.getvalue())

    def test_invalid(self):
        for notes,records,limit in [([self.note(),self.note()],[],1),
                                    ([],[self.record(),self.record()],1),
                                    ([],[],True)]:
            with self.assertRaises(ValueError):
                export_due_notes(notes,records,"2026-12-17",io.StringIO(),limit)
