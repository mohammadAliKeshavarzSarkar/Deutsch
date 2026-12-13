import unittest
from correction import correction_report
from homework_bridge import error_evidence

def annotation(**kw):
    a=dict(start=0,end=8,original="mit die ",replacement="mit den ",status="error",
           topic="Rektion",confirmed=True,explanation="Mit verlangt den Dativ.")
    a.update(kw)
    return a

class CorrectionTests(unittest.TestCase):
    def test_confirmed(self):
        r=correction_report("a","mit die Daten",[annotation()],True)
        self.assertEqual(len(r["error_evidence"]),1)
        self.assertFalse(r["mastery_verified"])

    def test_exclusions(self):
        for a in (annotation(status="style"),annotation(status="acceptable"),
                  annotation(status="uncertain"),annotation(confirmed=False)):
            self.assertEqual(correction_report("a","mit die Daten",[a],True)["error_evidence"],[])
        self.assertEqual(correction_report("a","mit die Daten",[annotation()])["error_evidence"],[])

    def test_invalid(self):
        for a in (annotation(original="wrong"),annotation(confirmed=1),
                  annotation(topic="unknown"),annotation(end=99),annotation(replacement="mit die ")):
            with self.assertRaises(ValueError): correction_report("a","mit die Daten",[a],True)

    def test_recurrence(self):
        a=correction_report("a","mit die Daten",[annotation()],True)
        b=correction_report("b","mit die Daten",[annotation()],True)
        self.assertEqual(error_evidence(a["error_evidence"]+b["error_evidence"])["recurring_codes"],["Rektion"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            correction_report("a","mit die Daten",[annotation(),annotation()],True)
