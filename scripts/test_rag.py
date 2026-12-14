import unittest
from dataclasses import asdict
from rag_corpus import load_corpus
from rag_chunking import CHUNKING_VERSION, DEFAULT_MAX_WORDS, DEFAULT_OVERLAP_WORDS
from rag_search import Index,tokens,citation_gate
from rag_benchmark import evaluate
from brain import grounded_decision

class RagTests(unittest.TestCase):
    def test_corpus(self):
        chunks=load_corpus()
        self.assertEqual(len(chunks),81)
        self.assertEqual(len({c.id for c in chunks}),81)
        for c in chunks:
            self.assertEqual(c.access,"public")
            self.assertEqual(c.rights_status,"license_unasserted")
            self.assertEqual(c.indexing_basis,"repository_local_allowlist")
            self.assertIs(c.redistribution_allowed,False)
            self.assertTrue(c.source_fields)
            if c.source_field == "topic_record":
                self.assertIn("rule" if c.domain == "grammar" else "example",c.source_fields)
            else:
                self.assertEqual(c.source_fields,(c.source_field,))
            self.assertEqual(c.chunking_version,CHUNKING_VERSION)
            self.assertEqual(c.char_count,len(c.text))
            self.assertEqual(c.word_count,len(c.text.split()))
            self.assertLessEqual(c.word_count,DEFAULT_MAX_WORDS)
            self.assertLessEqual(c.overlap_words,DEFAULT_OVERLAP_WORDS)
            self.assertGreaterEqual(c.chunk_index,1)
            self.assertGreaterEqual(c.chunk_count,1)
            self.assertEqual(len(c.revision),64)
            self.assertNotIn("answer",asdict(c))
            self.assertNotIn("prompt",asdict(c))
            self.assertTrue(c.document.startswith("knowledge/"))
            if c.retrieval_hint_status=="assistant_authored_unverified":
                self.assertIn("knowledge/retrieval/topic-enrichment.json",c.supplemental_documents)
            else:
                self.assertEqual(c.retrieval_hint_status,"not_applied")
            self.assertTrue(c.retrieval_text.startswith(c.topic))
        cards=[c for c in chunks if c.parent_id.startswith("grammar:concept:")]
        self.assertEqual(len(cards),48)
        self.assertTrue(all(c.review_status=="needs_human_review" and c.source_refs and c.origin=="assistant_authored" for c in cards))
        self.assertEqual(len({c.parent_id for c in cards}),12)
        hint_counts={}
        for chunk in chunks:
            if chunk.retrieval_hint_status=="assistant_authored_unverified":
                hint_counts[chunk.topic]=hint_counts.get(chunk.topic,0)+1
        self.assertEqual(len(hint_counts),33)
        self.assertTrue(all(value==1 for value in hint_counts.values()))
        self.assertEqual(chunks,load_corpus())

    def test_german_unicode(self):
        self.assertEqual(tokens("ÜBER Straße"),tokens("U\u0308ber STRASSE"))

    def test_ranking_filters(self):
        idx=Index()
        self.assertEqual(idx.search("Adjektivdeklination")[0]["topic"],"G02")
        hint_hits=idx.search("German adjective endings")
        hint_hit=hint_hits[0]
        self.assertEqual(hint_hit["topic"],"G02")
        self.assertIn("grammar:concept:G02",{h["id"] for h in hint_hits})
        self.assertNotIn("grammar:G02",{h["id"] for h in hint_hits})
        self.assertNotIn("retrieval_text",hint_hit)
        self.assertNotIn("German adjective endings",hint_hit["text"])
        self.assertEqual(idx.search("eine Entscheidung treffen",domain="vocabulary")[0]["id"],"vocabulary:V05")
        self.assertEqual(idx.search("Präpositionen",domain="vocabulary")[0]["id"],"vocabulary:V04")
        self.assertIn("grammar:G12",{h["id"] for h in idx.search("G12",topic="G12")})
        self.assertIn("grammar:concept:G12",{h["id"] for h in idx.search("G12",topic="G12")})
        self.assertEqual(idx.search("G12",domain="vocabulary"),[])

    def test_topic_level_ranking_uses_complete_topic_context(self):
        idx=Index()
        hits=idx.search_topics("Adjektivdeklination nach Artikeltyp",k=10)
        self.assertEqual(hits[0]["topic"],"G02")
        self.assertEqual(len({h["topic"] for h in hits}),len(hits))
        context=idx.topic_texts["G02"]
        for label in ("Unterscheidung","Beispiele","Typische Fehler"):
            self.assertIn(label,context)

    def test_abstention(self):
        idx=Index()
        self.assertEqual(idx.search(""),[])
        self.assertEqual(idx.search("der die das"),[])
        self.assertEqual(idx.search("xyzzyunbekannt"),[])
        self.assertEqual(grounded_decision(dict(intent="explain",objective="xyzzyunbekannt"))["action"],"insufficient_reference")

    def test_provenance(self):
        hits=Index().search("G12")
        self.assertTrue(citation_gate(hits,["grammar:G12"]))
        self.assertFalse(citation_gate(hits,["vocabulary:V01"]))
        self.assertFalse(citation_gate(hits,[]))
        for field in ("text","revision","access","locator","retrieval_hint_status","parent_id","source_field","section","chunk_index","chunk_count","chunking_version","source_refs","source_fields","rights_status","indexing_basis","redistribution_allowed"):
            with self.assertRaises(ValueError):
                citation_gate([dict(hits[0],**{field:"altered"})],["grammar:G12"])

    def test_input_validation(self):
        for kw in (dict(k=True),dict(k=0),dict(domain="private"),dict(topic="G99")):
            with self.assertRaises(ValueError): Index().search("Kasus",**kw)

    def test_brain(self):
        p=grounded_decision(dict(intent="explain",objective="G12"))
        self.assertIn("grammar:G12",{h["id"] for h in p["references"]})
        self.assertIn("grammar:concept:G12",{h["id"] for h in p["references"]})
        self.assertEqual(p["context_status"],"prototype_reference_only")
        self.assertEqual(p["references"][0]["evidence_role"],"reference_data_only")
        self.assertIs(p["source_access_verified"],False)
        p=grounded_decision(dict(intent="textbook",resource_id="book",objective="G12"))
        self.assertEqual(p["action"],"verify_source")
        self.assertNotIn("references",p)

    def test_benchmark(self):
        b=evaluate()
        print("RAG_BENCHMARK",b["corpus_size"],b["queries"],"Recall@5",b["recall"],"MRR@5",b["mrr"])
        self.assertEqual(b["queries"],14)
        self.assertGreaterEqual(b["recall"],0.8)
        self.assertGreaterEqual(b["mrr"],0.7)
