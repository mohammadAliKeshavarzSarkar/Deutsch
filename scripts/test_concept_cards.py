import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class ConceptCardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"knowledge/grammar/concept-cards.json").read_text(encoding="utf-8"))
        cls.cards={row["id"]:row for row in cls.data["cards"]}

    def test_twelve_cards_are_review_gated(self):
        self.assertEqual(len(self.cards),12)
        self.assertEqual(self.data["review_status"],"needs_human_review")
        self.assertEqual(self.data["authorship"],"assistant_authored")
        self.assertTrue(all(c["source_refs"] for c in self.cards.values()))

    def test_source_links_are_unique_and_on_ids_domain(self):
        for card in self.cards.values():
            self.assertEqual(len(card["source_refs"]),len(set(card["source_refs"])))
            self.assertTrue(all(url.startswith("https://grammis.ids-mannheim.de/") for url in card["source_refs"]))

    def test_precise_sources_for_high_risk_distinctions(self):
        self.assertIn("https://grammis.ids-mannheim.de/sgt/2262?termini=term",
                      self.cards["grammar:concept:G03"]["source_refs"])
        self.assertIn("https://grammis.ids-mannheim.de/progr%40mm/6876",
                      self.cards["grammar:concept:G04"]["source_refs"])
        self.assertIn("https://grammis.ids-mannheim.de/sgt/2233",
                      self.cards["grammar:concept:G11"]["source_refs"])

    def test_trotzdem_is_not_reduced_to_one_word_class(self):
        card=self.cards["grammar:concept:G08"]
        self.assertIn("Adverbkonnektor",card["distinction"])
        self.assertIn("Subjunktor",card["distinction"])
        self.assertTrue(any("systematische-grammatik/2602" in url for url in card["source_refs"]))

if __name__=="__main__":
    unittest.main()
