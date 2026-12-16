"""End-to-end lexical Brain diagnostics for S13.

These cases exercise grounded_decision -> tutor_context -> local BM25 retrieval.
A returned reference is only a candidate: the Brain must hand off for tutor review,
not generate an answer or imply answerability. Mixed-intent decomposition itself
is not implemented; its test records the safe handoff boundary, not intent parsing.
"""
import unittest

from brain import grounded_decision
from rag_search import Index


class BrainLexicalDiagnosticsTests(unittest.TestCase):
    def explain(self, objective):
        return grounded_decision({"intent": "explain", "objective": objective})

    def test_supported_natural_paraphrase_for_change_prepositions(self):
        result = self.explain(
            "Wechselpräpositionen bei einer Ortsangabe und einer Richtungsangabe"
        )
        self.assertEqual(result["action"], "tutor_handoff")
        self.assertEqual(result["context_status"], "prototype_reference_only")
        self.assertIn("G03", result["lesson_context"]["topics"])
        self.assertTrue(result["references"])
        self.assertNotIn("lesson_text", result)

    def test_supported_natural_paraphrase_for_connectors(self):
        result = self.explain(
            "Wie unterscheiden sich obwohl und trotzdem beim Satzbau?"
        )
        self.assertEqual(result["action"], "tutor_handoff")
        self.assertEqual(result["context_status"], "prototype_reference_only")
        self.assertIn("G08", result["lesson_context"]["topics"])
        self.assertTrue(result["references"])
        self.assertNotIn("lesson_text", result)

    def test_unrelated_negative_abstains_when_no_candidate_exists(self):
        result = self.explain(
            "Welche Eigenschaften haben supraleitende Qubits bei Quantenverschränkung?"
        )
        self.assertEqual(result["action"], "insufficient_reference")
        self.assertEqual(result["context_status"], "no_match")
        self.assertEqual(result["references"], [])
        self.assertNotIn("lesson_text", result)

    def test_keyword_overlap_only_produces_unverified_candidate_handoff(self):
        result = self.explain(
            "Wie funktionieren Konnektoren bei Quantencomputern?"
        )
        self.assertEqual(result["action"], "tutor_handoff")
        self.assertIn("G08", result["lesson_context"]["topics"])
        self.assertIn("tutor checks relevance, source support", result["reason"])
        self.assertIs(result["source_access_verified"], False)
        self.assertNotIn("answerability", result)
        self.assertNotIn("lesson_text", result)

    def test_mixed_supported_and_unsupported_request_is_not_auto_answered(self):
        result = self.explain(
            "Erkläre Wechselpräpositionen und Quantenverschränkung in supraleitenden Qubits."
        )
        self.assertEqual(result["action"], "tutor_handoff")
        self.assertIn("G03", result["lesson_context"]["topics"])
        self.assertEqual(result["context_status"], "prototype_reference_only")
        self.assertIn("tutor checks relevance, source support", result["reason"])
        self.assertNotIn("answerability", result)
        self.assertNotIn("lesson_text", result)
        # Current Brain does not split mixed requests into supported/unsupported
        # sub-intents. This is intentionally a diagnostic handoff, not a pass on
        # partial-answer handling or evidence coverage for the unsupported clause.

    def test_rights_and_source_fields_survive_natural_query_brain_handoff(self):
        objective = (
            "Wechselpräpositionen bei einer Ortsangabe und einer Richtungsangabe"
        )
        result = self.explain(objective)
        self.assertEqual(result["action"], "tutor_handoff")
        raw = {
            hit["id"]: hit
            for hit in Index().search(objective, k=20, topic="G03")
        }
        self.assertTrue(raw)
        returned = {
            chunk["id"]: chunk
            for group in result["lesson_context"]["references"]
            for chunk in group["chunks"]
        }
        self.assertTrue(returned)
        for ident, chunk in returned.items():
            self.assertIn(ident, raw)
            for field in (
                "rights_status",
                "indexing_basis",
                "redistribution_allowed",
                "source_fields",
            ):
                expected = raw[ident][field]
                if field == "source_fields":
                    expected = list(expected)
                self.assertEqual(chunk[field], expected)
            self.assertIs(chunk["redistribution_allowed"], False)


if __name__ == "__main__":
    unittest.main()
