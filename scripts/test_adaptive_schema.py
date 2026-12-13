import unittest
from curriculum import adaptive_allocate
from validate_repository import load
from jsonschema import Draft202012Validator, FormatChecker, ValidationError

class AdaptiveTests(unittest.TestCase):
    def test_budgets(self):
        for n in (0,1,5,6,60,480,900):
            a=adaptive_allocate(n,{})
            self.assertEqual(sum(a.values()),n)
            self.assertTrue(all(v>=min(15,n//6) for v in a.values()))
    def test_evidence(self):
        base=adaptive_allocate(480,{})
        self.assertEqual(base,adaptive_allocate(480,{"grammar":{"reviewed":False,"recurring_errors":99}}))
        self.assertGreater(adaptive_allocate(480,{"grammar":{"reviewed":True,"recurring_errors":5}})["grammar"],base["grammar"])
    def test_invalid(self):
        for r in ({"correct":2,"total":1},{"overdue":-1},{"missing_tasks":True}):
            with self.assertRaises(ValueError):
                adaptive_allocate(480,{"grammar":dict(r,reviewed=True)})

class SchemaTests(unittest.TestCase):
    def validator(self,path):
        schema=load(path)
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema,format_checker=FormatChecker())
    def test_lexicon(self):
        v=self.validator("knowledge/lexicon/entry.schema.json")
        for r in load("knowledge/lexicon/examples.json"):
            v.validate(r)
            for bad in (dict(r,origin="external"),dict(r,verification="verified"),dict(r,lemma="")):
                with self.assertRaises(ValidationError): v.validate(bad)
    def test_retention(self):
        v=self.validator("knowledge/retention/private-record.schema.json")
        r=dict(id="fixture",kind="grammar",state="aktiv",stage=0,due="2026-12-17")
        v.validate(r)
        for bad in (dict(r,stage=5),dict(r,due="2026-02-30"),dict(r,delayed_transfer_verified="yes")):
            with self.assertRaises(ValidationError): v.validate(bad)
