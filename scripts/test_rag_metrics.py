import unittest
from rag_metrics import unique_topic_hits,score_topics

def hit(ident,topic):
    return {"id":ident,"topic":topic}

class RetrievalMetricTests(unittest.TestCase):
    def test_deduplicates_chunks_by_topic_and_preserves_best_rank(self):
        rows=[hit("grammar:G02","G02"),
              hit("grammar:concept:G02","G02"),
              hit("grammar:G07","G07"),
              hit("vocabulary:V04","V04")]
        selected=unique_topic_hits(rows,k=2)
        self.assertEqual([x["id"] for x in selected],
                         ["grammar:G02","grammar:G07"])
        self.assertEqual([x["topic"] for x in selected],["G02","G07"])

    def test_scores_gold_topics_not_chunk_ids(self):
        rows=[hit("grammar:concept:G02","G02"),
              hit("grammar:G02","G02"),
              hit("grammar:G07","G07"),
              hit("vocabulary:V04","V04")]
        result=score_topics(rows,["grammar:G02","vocabulary:V04"],k=3)
        self.assertEqual(result["topics"],["G02","G07","V04"])
        self.assertEqual(result["recall"],1.0)
        self.assertEqual(result["rr"],1.0)
        self.assertEqual([x["id"] for x in result["hits"]],
                         ["grammar:concept:G02","grammar:G07","vocabulary:V04"])

    def test_empty_gold_is_not_scored_as_relevant(self):
        result=score_topics([hit("grammar:G02","G02")],[],k=5)
        self.assertIsNone(result["recall"])
        self.assertIsNone(result["rr"])
        self.assertEqual(result["topics"],["G02"])

    def test_invalid_k_and_topic_metadata_rejected(self):
        for k in (0,True,21):
            with self.assertRaises(ValueError):
                unique_topic_hits([],k=k)
        with self.assertRaises(ValueError):
            unique_topic_hits([{"id":"grammar:G02"}])
        with self.assertRaises(ValueError):
            score_topics([],["G02"],k=5)

    def test_topic_limit_is_respected(self):
        rows=[hit("grammar:G02","G02"),hit("grammar:G07","G07"),
              hit("grammar:G09","G09")]
        self.assertEqual(len(unique_topic_hits(rows,k=1)),1)
        self.assertEqual(len(unique_topic_hits(rows,k=3)),3)

if __name__=="__main__":
    unittest.main()
