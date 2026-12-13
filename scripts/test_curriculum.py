import unittest
from curriculum import sessions,allocate
class CurriculumTests(unittest.TestCase):
    def test_schedule(self):
        s=sessions("2025-01-01","2025-01-15",{2:60,3:180,4:180,5:60})
        self.assertEqual(len(s),8)
        self.assertEqual(sum(v for _,v in s),960)
    def test_budget(self):
        self.assertEqual(sum(allocate(481,{"a":25,"b":75}).values()),481)
    def test_invalid(self):
        with self.assertRaises(ValueError): sessions("2025-01-15","2025-01-01",{2:60})
        with self.assertRaises(ValueError): allocate(60,{"a":0})
