import unittest
from rag_policy import Policy,rank,search
from rag_calibrate import MIXED_CASES
from rag_calibrate import CALIBRATION,TRANSFER,metrics,select,policy_gate,prepare,failure_class,best_chunk_per_topic,topic_balanced_rank,expanded_dense_candidates
from rag_challenge_v2 import CASES as CHALLENGE_V2
from rag_challenge import CASES
from rag_search import Index
from rag_hybrid import HybridIndex
from test_rag_hybrid import FixtureEncoder

class PolicyTests(unittest.TestCase):
    def setUp(self):
        idx=Index()
        self.a=next(h for h in idx.search("G02",topic="G02") if h["id"]=="grammar:G02")
        self.b=next(h for h in idx.search("G07",topic="G07") if h["id"]=="grammar:G07")

    def test_gate(self):
        self.assertEqual(rank([self.a],[dict(self.b,score=.79)],Policy(.8,.04,.5)),[])
        self.assertEqual(rank([self.a],[],Policy(.8,.04,.5)),[])

    def test_band_and_lexical_only(self):
        p=Policy(.8,.03,.5)
        self.assertEqual([h["id"] for h in rank([self.a],[dict(self.b,score=.9)],p)],[self.b["id"]])
        self.assertEqual([h["id"] for h in rank([self.a],[dict(self.b,score=.9),dict(self.a,score=.85)],p)],[self.b["id"]])

    def test_absolute_acceptance_applies_to_each_candidate(self):
        hits=rank([self.a],[dict(self.b,score=.90),dict(self.a,score=.79)],
                  Policy(.80,.50,.5))
        self.assertEqual([h["id"] for h in hits],[self.b["id"]])

    def test_rerank(self):
        result=rank([self.a],[dict(self.b,score=.9),dict(self.a,score=.89)],Policy(.8,.03,.5))
        self.assertEqual(result[0]["id"],self.a["id"])
        self.assertEqual(result[0]["cosine"],.89)

    def test_invalid(self):
        for v in (float("nan"),True,1.1):
            with self.assertRaises(ValueError): Policy(v,.04,.5)
        with self.assertRaises(ValueError): rank([],[dict(self.a,score=2)],Policy(.8,.04,.5))
        with self.assertRaises(ValueError): rank([],[dict(self.a,score=.9,text="altered")],Policy(.8,.04,.5))

    def test_calibration_sets(self):
        self.assertEqual(len(CALIBRATION),36)
        self.assertEqual(sum(bool(x[2]) for x in CALIBRATION),24)
        self.assertEqual(sum(not x[2] for x in CALIBRATION),12)
        legacy=[r for group in (CALIBRATION,TRANSFER,CASES) for r in group]
        ids=[r[0] for r in legacy]+[r["id"] for r in CHALLENGE_V2]
        queries=[r[1] for r in legacy]+[r["query"] for r in CHALLENGE_V2]
        self.assertEqual(len(set(ids)),len(ids))
        self.assertEqual(len(set(queries)),len(queries))

    def test_policy_metrics_deduplicate_multiple_chunks_per_topic(self):
        idx=Index()
        g02=[h for h in idx.search("G02",topic="G02")]
        self.assertEqual({h["topic"] for h in g02},{"G02"})
        self.assertGreaterEqual(len(g02),2)
        g07=idx.search("G07",topic="G07")
        prepared=[("positive","query",("grammar:G02",),[dict(g07[0],score=2.0)],
                   [dict(g02[0],score=.95),dict(g02[1],score=.94),dict(g07[0],score=.93)],
                   [dict(g02[0],score=.95),dict(g02[1],score=.94),dict(g07[0],score=.93)]),
                  ("negative","unsupported",(),[],[],[])]
        result=metrics(prepared,Policy(.8,.5,0))
        positive=result["cases"][0]
        self.assertEqual(positive["retrieved_topics"],["G02","G07"])
        self.assertEqual(positive["recall"],1.0)
        self.assertEqual(positive["semantic_top_cosine"],.95)
        self.assertAlmostEqual(positive["semantic_top_margin"],.01)
        self.assertEqual(positive["semantic_top_topic"],"G02")
        self.assertEqual(positive["lexical_top_bm25_score"],2.0)
        self.assertEqual(positive["lexical_top_topic"],"G07")
        self.assertFalse(positive["top_topic_agreement"])
        self.assertTrue(positive["accepted"])
        negative=result["cases"][1]
        self.assertTrue(negative["abstained"])
        self.assertIsNone(negative["semantic_top_cosine"])
        self.assertEqual(result["negative_abstention"],1.0)
        self.assertEqual(result["failure_counts"],{"complete_hit":1,"unsupported_abstained":1})

    def test_topic_balancing_removes_duplicate_chunks_without_losing_topics(self):
        a,b=self.a,self.b
        duplicates=[dict(a,score=.95),dict(a,score=.94,id="grammar:G02:other"),
                    dict(b,score=.93)]
        balanced=best_chunk_per_topic(duplicates)
        self.assertEqual([h["topic"] for h in balanced],["G02","G07"])
        self.assertEqual(balanced[0]["id"],a["id"])
        self.assertEqual(len(best_chunk_per_topic(balanced)),2)
        with self.assertRaises(ValueError):
            best_chunk_per_topic([{"id":"x","score":.9}])

    def test_topic_balanced_rank_does_not_change_live_rank(self):
        idx=Index()
        g02=idx.search("G02",topic="G02")
        g07=idx.search("G07",topic="G07")
        self.assertGreaterEqual(len(g02),2)
        a,b=g02[0],g07[0]
        p=Policy(.8,.5,0)
        # Use distinct, corpus-authentic chunks. citation_gate intentionally
        # rejects fabricated IDs and altered evidence metadata.
        lexical=[dict(g02[0],score=2),dict(g02[1],score=1.9),dict(b,score=1.8)]
        dense=[dict(g02[0],score=.95),dict(g02[1],score=.94),
               dict(b,score=.93)]
        live=rank(lexical,dense,p,k=20)
        experiment=topic_balanced_rank(lexical,dense,p,k=20)
        self.assertEqual(len(live),3)
        self.assertEqual({h["topic"] for h in experiment},{"G02","G07"})
        self.assertEqual(len(experiment),2)
        self.assertEqual({h["id"] for h in live},{h["id"] for h in dense})

    def test_candidate_expansion_recovers_section_only_topic(self):
        a,b=self.a,self.b
        dense=[dict(b,score=.90)]
        raw=[dict(a,score=.95),dict(b,score=.85)]
        expanded=expanded_dense_candidates(dense,raw)
        self.assertEqual([h["topic"] for h in expanded],["G02","G07"])
        self.assertEqual([h["score"] for h in expanded],[.95,.90])
        prepared=[("p","positive",(a["id"],),[],dense,raw),
                  ("n","unsupported",(),[],[],[dict(b,score=.91)])]
        p=Policy(.8,.5,0)
        self.assertEqual(metrics(prepared,p)["recall"],0)
        trial=metrics(prepared,p,expand_candidates=True)
        self.assertEqual(trial["recall"],1)
        self.assertEqual(trial["negative_abstention"],0)

    def test_candidate_expansion_rejects_tampering(self):
        a=self.a
        for raw in ([dict(a,score=.95,text="altered")],
                    [dict(a,score=float("nan"))],
                    [dict(a,score=.9),dict(a,score=.8)]):
            with self.assertRaises(ValueError):
                expanded_dense_candidates([],raw)

    def test_experimental_corroboration(self):
        a,b=self.a,self.b
        p=Policy(.8,.5,0)
        prepared=[("p","positive",(a["id"],),[dict(a,score=2)],
                   [dict(a,score=.91),dict(b,score=.90)],[]),
                  ("n","unsupported",(),[dict(a,score=2)],
                   [dict(b,score=.90)],[])]
        baseline=metrics(prepared,p)
        trial=metrics(prepared,p,require_corroboration=True)
        self.assertEqual(baseline["negative_abstention"],0)
        self.assertEqual(trial["negative_abstention"],1)
        self.assertEqual(trial["recall"],1)
        self.assertEqual(trial["cases"][0]["retrieved_topics"],["G02"])
        # Agreement can still falsely accept unsupported requests.
        agreed=[prepared[0],("n","unsupported",(),[dict(b,score=2)],
                            [dict(b,score=.90)],[])]
        self.assertEqual(metrics(agreed,p,require_corroboration=True)["negative_abstention"],0)
        # A valid semantic paraphrase without lexical overlap can be lost.
        absent=[("p","positive",(a["id"],),[],[dict(a,score=.91)],[]),prepared[1]]
        self.assertEqual(metrics(absent,p,require_corroboration=True)["recall"],0)

    def test_failure_classification(self):
        gold=("grammar:G02",)
        a,b=self.a,self.b
        miss={"recall":0,"topics":["G07"]}
        for expected, ranked, dense, lex in (
            ("positive_abstained",[],[a],[]),
            ("rank_cutoff",[b,a],[a,b],[]),
            ("policy_filtered",[b],[a,b],[]),
            ("lexical_only_candidate",[b],[b],[a]),
            ("candidate_missing",[b],[b],[]),
        ):
            self.assertEqual(failure_class(gold,miss,ranked,dense,lex),expected)
        self.assertEqual(failure_class(gold,{"recall":1,"topics":["G02"]},[a],[a],[]),"complete_hit")
        self.assertEqual(failure_class((),miss,[b],[b],[]),"unsupported_accepted")
        self.assertEqual(failure_class((),miss,[],[],[]),"unsupported_abstained")

    def test_prepare_accepts_v2_case_objects(self):
        idx=HybridIndex(FixtureEncoder())
        prepared=prepare(idx,CHALLENGE_V2[:2])
        self.assertEqual(len(prepared),2)
        self.assertEqual(prepared[0][0],CHALLENGE_V2[0]["id"])
        self.assertEqual(prepared[0][2],tuple(CHALLENGE_V2[0]["gold"]))

    def test_mixed_diagnostic_is_separate(self):
        self.assertEqual(len(MIXED_CASES),8)
        self.assertEqual(sum(bool(x[2]) for x in MIXED_CASES),4)
        legacy=[r[0] for group in (CALIBRATION,TRANSFER,CASES) for r in group]
        legacy.extend(r["id"] for r in CHALLENGE_V2)
        self.assertFalse(set(legacy)&{r[0] for r in MIXED_CASES})
        prepared=prepare(HybridIndex(FixtureEncoder()),MIXED_CASES)
        result=metrics(prepared,Policy(.8,.5,0))
        self.assertEqual(len(result["cases"]),8)
        self.assertFalse(policy_gate(result)["production_ready"])

    def test_selection(self):
        prepared=[("p","positive",(self.a["id"],),[],[dict(self.a,score=.89)],[dict(self.a,score=.89)]),
                  ("n","negative",(),[],[dict(self.b,score=.81)],[dict(self.b,score=.81)])]
        selected=select(prepared)
        self.assertIsNotNone(selected)
        self.assertEqual(selected[1]["recall"],1)
        self.assertEqual(selected[1]["negative_abstention"],1)
        self.assertIsNone(select([prepared[0],("n","negative",(),[],[dict(self.b,score=.95)],[dict(self.b,score=.95)])]))

    def test_selection_prefers_wider_band_when_metrics_tie(self):
        prepared=[("p","positive",(self.a["id"],),[],[dict(self.a,score=.90)],[dict(self.a,score=.90)]),
                  ("n","negative",(),[],[dict(self.b,score=.70)],[dict(self.b,score=.70)])]
        policy,_=select(prepared)
        self.assertEqual(policy.accept,.76)
        self.assertEqual(policy.band,.60)
        self.assertEqual(policy.lexical_weight,0)

    def test_generalization_gate_fails_closed(self):
        calibration={"recall":0.5,"negative_abstention":0.75}
        failed={"recall":0.0,"negative_abstention":1.0}
        gate=policy_gate(calibration)
        self.assertEqual(gate["status"],"experimental_only_independent_validation_required")
        self.assertFalse(gate["generalization_passed"])
        self.assertEqual(gate["generalization_status"],"not_independently_validated")
        self.assertFalse(gate["production_ready"])
        self.assertFalse(gate["brain_default_enabled"])

    def test_generalization_gate_is_experimental_only(self):
        passed=policy_gate({"recall":0.5,"negative_abstention":0.75})
        self.assertEqual(passed["status"],"experimental_only_independent_validation_required")
        self.assertFalse(passed["generalization_passed"])
        self.assertFalse(passed["production_ready"])
        self.assertFalse(passed["brain_default_enabled"])
        blocked=policy_gate({"recall":0.49,"negative_abstention":0.75})
        self.assertEqual(blocked["status"],"blocked_calibration")

    def test_search_interface(self):
        idx=HybridIndex(FixtureEncoder())
        p=search(idx,"G02",Policy(.8,.04,.25),topic="G02")
        self.assertEqual(p[0]["id"],"grammar:G02")
        self.assertEqual(search(idx,"der die das",Policy(.8,.04,.25)),[])
