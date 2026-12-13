import unittest
from rag_challenge_v2 import CASES,evaluate
from rag_search import Index

class ChallengeV2Tests(unittest.TestCase):
    def test_complete_topic_coverage(self):
        chunks=Index().chunks
        expected_topics={c.topic for c in chunks}
        positive=[case for case in CASES if case["gold"]]
        covered={ident.split(":")[-1] for case in positive for ident in case["gold"]}
        self.assertEqual(len(positive),33)
        self.assertEqual(covered,expected_topics)
        self.assertEqual(len({case["id"] for case in CASES}),45)
        self.assertEqual(len({case["query"] for case in CASES}),45)
        self.assertTrue(all(set(case["gold"])<={c.id for c in chunks} for case in CASES))

    def test_negative_and_positive_counts(self):
        self.assertEqual(sum(bool(x["gold"]) for x in CASES),33)
        self.assertEqual(sum(not x["gold"] for x in CASES),12)

    def test_lexical_baseline_is_measured_not_assumed(self):
        result=evaluate()
        print("RAG_CHALLENGE_V2_BM25",result["positive"],result["negative"],
              "coverage",result["topic_coverage"],"Recall@5",result["recall"],
              "MRR@5",result["mrr"],"negative_abstention",result["negative_abstention"])
        self.assertEqual(result["benchmark"],"challenge-v2")
        self.assertEqual(result["topic_coverage"],33)
        self.assertEqual(len(result["cases"]),45)
        self.assertTrue(all(len(x["retrieved_topics"])==len(set(x["retrieved_topics"])) for x in result["cases"]))
        self.assertTrue(all(len(x["hits"])<=5 for x in result["cases"]))
        for key in ("recall","mrr","negative_abstention"):
            self.assertTrue(0<=result[key]<=1)
