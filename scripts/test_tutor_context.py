import json
import unittest

from brain import grounded_decision
from rag_search import Index
from tutor_context import build_correction_context,build_explanation_context


class TrackingIndex:
    def __init__(self):
        self.inner=Index()
        self.chunks=self.inner.chunks
        self.queries=[]

    def search(self,query,**kwargs):
        self.queries.append(query)
        return self.inner.search(query,**kwargs)


class TutorContextTests(unittest.TestCase):
    def test_explanation_context_groups_chunks_by_topic(self):
        pack=build_explanation_context("G02")
        self.assertEqual(pack["kind"],"explanation_context")
        self.assertEqual(pack["status"],"prototype_reference_only")
        self.assertEqual(pack["topics"],["G02"])
        group=pack["references"][0]
        self.assertEqual(group["topic"],"G02")
        ids={chunk["id"] for chunk in group["chunks"]}
        self.assertEqual(ids,{"grammar:G02","grammar:concept:G02","grammar:concept:G02:distinction","grammar:concept:G02:examples","grammar:concept:G02:common-errors"})
        self.assertTrue(any(chunk["source_refs"] for chunk in group["chunks"]))
        self.assertTrue(all(chunk["evidence_role"]=="reference_data_only"
                            for chunk in group["chunks"]))

    def assert_rights_preserved(self, pack):
        index=Index()
        self.assertTrue(pack["references"])
        for group in pack["references"]:
            topic=group["topic"]
            raw={h["id"]:h for h in index.search(topic,k=20,topic=topic)}
            for chunk in group["chunks"]:
                for field in ("rights_status","indexing_basis","redistribution_allowed"):
                    self.assertEqual(chunk[field],raw[chunk["id"]][field])
                self.assertEqual(chunk["source_fields"],list(raw[chunk["id"]]["source_fields"]))
                self.assertIs(chunk["redistribution_allowed"],False)

    def test_explanation_rights_preserved_at_brain_boundary(self):
        result=grounded_decision({"intent":"explain","objective":"G02"})
        self.assert_rights_preserved(result["lesson_context"])
        self.assertEqual(result["references"],[c for g in result["lesson_context"]["references"] for c in g["chunks"]])

    def test_correction_rights_preserved(self):
        self.assert_rights_preserved(build_correction_context({"feedback":[
            {"status":"error","confirmed":True,"topic":"Rektion"}]}))

    def test_search_aliases_never_appear_as_evidence(self):
        pack=build_explanation_context("German adjective endings")
        serialized=json.dumps(pack,ensure_ascii=False)
        self.assertNotIn("retrieval_text",serialized)
        evidence_text=" ".join(chunk["text"] for group in pack["references"] for chunk in group["chunks"])
        self.assertNotIn("German adjective endings",evidence_text)
        for group in pack["references"]:
            statuses=[chunk["retrieval_hint_status"] for chunk in group["chunks"]]
            self.assertEqual(statuses.count("assistant_authored_unverified"),1)
            self.assertTrue(all(value in ("assistant_authored_unverified","not_applied")
                                for value in statuses))

    def test_brain_explanation_returns_context_not_a_generated_lesson(self):
        result=grounded_decision({"intent":"explain","objective":"G08"})
        self.assertEqual(result["action"],"tutor_handoff")
        self.assertEqual(result["context_status"],"prototype_reference_only")
        self.assertIn("lesson_context",result)
        self.assertNotIn("lesson_text",result)
        self.assertEqual(result["lesson_context"]["topics"],["G08"])

    def test_no_match_abstains(self):
        pack=build_explanation_context("xylophone astrophysics quantum entanglement")
        self.assertEqual(pack["status"],"no_match")
        self.assertEqual(pack["references"],[])
        result=grounded_decision({"intent":"explain",
                                  "objective":"xylophone astrophysics quantum entanglement"})
        self.assertEqual(result["action"],"insufficient_reference")

    def test_correction_context_queries_only_confirmed_error_topic_codes(self):
        tracker=TrackingIndex()
        report={
            "submission":"PRIVATE LEARNER SENTENCE MUST NOT ENTER RETRIEVAL",
            "feedback":[
                {"status":"error","confirmed":True,"topic":"Rektion",
                 "original":"wartet auf","replacement":"hängt von",
                 "explanation":"synthetic private feedback"},
                {"status":"error","confirmed":False,"topic":"Flexion",
                 "original":"die","replacement":"den","explanation":"unconfirmed"},
                {"status":"style","confirmed":True,"topic":"Register",
                 "original":"super","replacement":"sehr gut","explanation":"style only"}
            ]
        }
        pack=build_correction_context(report,index=tracker)
        self.assertEqual(pack["kind"],"correction_reference_context")
        self.assertEqual(pack["status"],"prototype_reference_only")
        self.assertEqual(pack["error_codes"],["Rektion"])
        self.assertEqual(pack["topics"],["G03","G04","G18","V04"])
        self.assertEqual(tracker.queries,["G03","G04","G18","V04"])
        serialized=json.dumps(pack,ensure_ascii=False)
        self.assertNotIn("PRIVATE LEARNER SENTENCE",serialized)
        self.assertNotIn("synthetic private feedback",serialized)
        self.assertNotIn("submission",serialized)
        self.assertNotIn("wartet auf",serialized)

    def test_unconfirmed_or_style_only_report_has_no_references(self):
        report={"feedback":[
            {"status":"style","confirmed":True,"topic":"Register"},
            {"status":"error","confirmed":False,"topic":"Flexion"}]}
        pack=build_correction_context(report)
        self.assertEqual(pack["status"],"no_match")
        self.assertEqual(pack["references"],[])
        self.assertEqual(pack["topics"],[])

    def test_unknown_confirmed_error_code_is_rejected(self):
        with self.assertRaises(ValueError):
            build_correction_context({"feedback":[
                {"status":"error","confirmed":True,"topic":"UNKNOWN"}]})

    def test_invalid_inputs_are_rejected(self):
        for objective in ("",None,12,"x"*501):
            with self.assertRaises(ValueError):
                build_explanation_context(objective)
        with self.assertRaises(ValueError):
            build_correction_context({"feedback":"not a list"})


if __name__=="__main__":
    unittest.main()
