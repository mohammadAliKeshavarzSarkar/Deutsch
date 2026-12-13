import json
import unittest
from pathlib import Path
from vocabulary_retrieval import recommend

def package(id, module="V03", high=40):
    return dict(id=id, vocabulary_modules=[module],
                duration_estimate_minutes={"min":20,"max":high})

class VocabularyRetrievalTests(unittest.TestCase):
    def test_budget_and_order(self):
        cat={"packages":[package("B"),package("A"),package("C",high=25)]}
        result=recommend(cat,{"V03":{"reviewed":True,"correct":2,"total":5}},65)
        self.assertEqual([p["id"] for p in result],["A","C"])
        self.assertEqual(sum(p["reserved_minutes"] for p in result),65)
        self.assertTrue(all(p["runtime_ready"] is False for p in result))

    def test_priority(self):
        cat={"packages":[package("A"),package("B","V06")]}
        e={"V03":{"reviewed":True,"overdue":1},"V06":{"reviewed":True,"recurring_errors":3}}
        self.assertEqual(recommend(cat,e,40)[0]["id"],"B")

    def test_unreviewed(self):
        self.assertEqual(recommend({"packages":[package("A")]},
                         {"V03":{"reviewed":1,"overdue":5}},60),[])

    def test_unmapped(self):
        self.assertEqual(recommend({"packages":[package("A")]},
                         {"V12":{"reviewed":True,"overdue":5}},60),[])

    def test_invalid(self):
        cat={"packages":[package("A")]}
        for e in ({"V99":{}},{"V03":{"reviewed":True,"correct":3,"total":2}},
                  {"V03":{"reviewed":True,"overdue":True}}):
            with self.assertRaises(ValueError):
                recommend(cat,e,60)
        with self.assertRaises(ValueError):
            recommend(cat,{},True)

    def test_duplicate_and_duration(self):
        for ps in ([package("A"),package("A")],[package("A",high=10)]):
            with self.assertRaises(ValueError):
                recommend({"packages":ps},{},60)

    def test_real_catalogue(self):
        path=Path(__file__).resolve().parents[1]/"textbooks/chapter-mappings/vocabulary-catalogue.json"
        cat=json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(len(cat["packages"]),42)
        e={"V03":{"reviewed":True,"overdue":5}}
        result=recommend(cat,e,90)
        self.assertTrue(result)
        self.assertLessEqual(sum(p["reserved_minutes"] for p in result),90)
        self.assertTrue(all(p["status"]=="inspection_only" and not p["runtime_ready"] for p in result))

if __name__ == "__main__":
    unittest.main()
