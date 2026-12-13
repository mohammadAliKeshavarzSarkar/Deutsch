import unittest
from textbook_retrieval import recommend

class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.catalogue={"chapters":[
            dict(id="GA-001",chapter=1,grammar_modules=["G07"],proposed_exercises="2"),
            dict(id="GA-002",chapter=2,grammar_modules=["G07","G08"],proposed_exercises="3"),
            dict(id="GA-003",chapter=3,grammar_modules=["G08"],proposed_exercises=None)]}
    def test_reviewed_priority(self):
        r=recommend(self.catalogue,{"G08":{"reviewed":True,"overdue":2}},60)
        self.assertEqual([x["id"] for x in r],["GA-002"])
        self.assertIs(r[0]["runtime_ready"],False)
    def test_unreviewed(self):
        self.assertEqual(recommend(self.catalogue,{"G07":{"reviewed":False,"overdue":5}},120),[])
    def test_budget_and_tie(self):
        e={"G07":{"reviewed":True,"recurring_errors":2}}
        self.assertEqual(recommend(self.catalogue,e,59),[])
        self.assertEqual([x["id"] for x in recommend(self.catalogue,e,120)],["GA-001","GA-002"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            recommend(self.catalogue,{"G07":{"reviewed":True,"overdue":True}},60)
        with self.assertRaises(ValueError):
            recommend(self.catalogue,{"unknown":{}},60)

    def test_variable_duration(self):
        self.catalogue["chapters"][0]["duration_minutes"]={"min":30,"max":40}
        self.catalogue["chapters"][1]["duration_minutes"]={"min":20,"max":25}
        e={"G07":{"reviewed":True,"overdue":2}}
        r=recommend(self.catalogue,e,65)
        self.assertEqual(sum(x["reserved_minutes"] for x in r),65)
        self.assertEqual([x["id"] for x in recommend(self.catalogue,e,30)],["GA-002"])
        self.catalogue["chapters"][0]["duration_minutes"]={"min":40,"max":30}
        with self.assertRaises(ValueError):
            recommend(self.catalogue,e,65)

    def test_variable_duration_and_skip(self):
        self.catalogue["chapters"][0]["duration_estimate_minutes"]={"min":45,"max":60}
        self.catalogue["chapters"][1]["duration_estimate_minutes"]={"min":25,"max":35}
        e={"G07":{"reviewed":True,"overdue":2}}
        r=recommend(self.catalogue,e,40)
        self.assertEqual([(x["id"],x["reserved_minutes"]) for x in r],[("GA-002",35)])
        self.assertEqual(len(recommend(self.catalogue,e,95)),2)
    def test_invalid_duration(self):
        self.catalogue["chapters"][0]["duration_estimate_minutes"]={"min":True,"max":35}
        with self.assertRaises(ValueError):
            recommend(self.catalogue,{"G07":{"reviewed":True,"overdue":2}},60)

    def test_variable_duration(self):
        self.catalogue["chapters"][0]["duration_estimate_minutes"]={"min":45,"max":60}
        self.catalogue["chapters"][1]["duration_estimate_minutes"]={"min":20,"max":30}
        e={"G07":{"reviewed":True,"overdue":2}}
        result=recommend(self.catalogue,e,30)
        self.assertEqual([x["id"] for x in result],["GA-002"])
        self.assertEqual(result[0]["reserved_minutes"],30)
    def test_invalid_duration(self):
        self.catalogue["chapters"][0]["duration_estimate_minutes"]={"min":30,"max":20}
        with self.assertRaises(ValueError):
            recommend(self.catalogue,{"G07":{"reviewed":True,"overdue":2}},60)
