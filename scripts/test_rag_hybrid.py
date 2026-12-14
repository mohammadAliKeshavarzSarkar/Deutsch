import unittest
from rag_search import Index
from rag_hybrid import HybridIndex, fuse, E5Encoder
from rag_challenge import evaluate
from tempfile import TemporaryDirectory
from pathlib import Path

class FixtureEncoder:
    """Synthetic unit vectors for mechanics tests, never a semantic benchmark."""
    def encode(self,texts):
        v=[1.0]+[0.0]*383
        return [v[:] for _ in texts]

class HybridTests(unittest.TestCase):
    def test_challenge(self):
        r=evaluate()
        print("RAG_CHALLENGE_LEXICAL",r["positive"],r["negative"],"Recall@5",r["recall"],"MRR@5",r["mrr"],"negative_abstention",r["negative_abstention"],"mean_ms",r["mean_query_ms"])
        self.assertEqual((r["positive"],r["negative"]),(14,4))
        self.assertTrue(all(0<=r[k]<=1 for k in ("recall","mrr","negative_abstention")))
        self.assertTrue(all(len(x["retrieved_topics"])==len(set(x["retrieved_topics"])) for x in r["cases"]))

    def test_fusion(self):
        idx=Index()
        a=[h for h in idx.search("G02",topic="G02") if h["id"]=="grammar:G02"]
        b=[h for h in idx.search("G07",topic="G07") if h["id"]=="grammar:G07"]
        self.assertEqual(fuse(a,b+a)[0]["id"],"grammar:G02")
        self.assertEqual(fuse([],[]),[])
        with self.assertRaises(ValueError): fuse(a,a+a)
        with self.assertRaises(ValueError): fuse(a,[dict(b[0],text="altered")])

    def test_parent_level_semantic_ranking_and_raw_chunk_diagnostics(self):
        idx=HybridIndex(FixtureEncoder())
        self.assertEqual(len(idx.topics),33)
        hits=idx.search("G02",k=20,method="semantic")
        self.assertEqual(len({h["topic"] for h in hits}),len(hits))
        raw=idx.search_chunks("G02",k=20,method="semantic")
        self.assertLess(len({h["topic"] for h in raw}),len(raw))
        self.assertGreater(len({h["topic"] for h in raw}),0)

    def test_semantic_mechanics(self):
        idx=HybridIndex(FixtureEncoder())
        p=idx.search("Kasus",topic="G01",method="semantic")
        self.assertEqual(p[0]["id"],"grammar:G01")
        self.assertAlmostEqual(p[0]["score"],1)
        self.assertEqual(idx.search("Kasus",topic="G01")[0]["method"],"hybrid_rrf")
        self.assertEqual(idx.search("der die das"),[])
        self.assertIn("grammar:G02",{x["id"] for x in idx.search("G02",method="bm25",topic="G02")})
        with self.assertRaises(ValueError): idx.search("Kasus",min_cosine=float("nan"))

    def test_offline_gate(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError): E5Encoder(Path(d)/"missing")
