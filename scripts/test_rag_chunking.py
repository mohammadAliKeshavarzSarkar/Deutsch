import unittest
from hashlib import sha256
from rag_chunking import (Section, chunk_document, chunk_report,
                          validate_e5_input, encode_in_batches, MAX_WORDS)

REV=sha256(b"source revision").hexdigest()

def build(sections, **kwargs):
    defaults=dict(parent_id="grammar:concept:G02", title="Adjektivdeklination",
        topic="G02", language="de", access="public", rights="original_repository_content",
        origin="assistant_authored", review_status="needs_human_review",
        source_refs=("https://grammis.ids-mannheim.de/systematische-grammatik/276",),
        locator="concept-cards.json#G02", revision_hash=REV,
        hints=("Adjektivendungen", "German adjective endings"))
    defaults.update(kwargs)
    return chunk_document(sections=sections, **defaults)

class ChunkingTests(unittest.TestCase):
    def test_short_atomic_record_remains_one_chunk(self):
        text=" ".join("Wort"+str(i) for i in range(35))
        chunks=build([Section("example","examples",text,atomic=True)])
        self.assertEqual(len(chunks),1)
        self.assertEqual(chunks[0].text,text)
        self.assertEqual(chunks[0].overlap_words,0)

    def test_atomic_over_limit_fails_closed(self):
        text=" ".join("Wort"+str(i) for i in range(181))
        with self.assertRaises(ValueError):
            build([Section("rule","rule",text,atomic=True)])

    def test_long_section_chunks_with_local_overlap_and_coverage(self):
        words=["token"+str(i) for i in range(401)]
        text=" ".join(words)
        chunks=build([Section("explanation","explanation",text)])
        self.assertEqual([c.word_count for c in chunks],[180,180,89])
        self.assertEqual([c.overlap_words for c in chunks],[0,24,24])
        self.assertEqual(chunks[0].text.split()[156:],chunks[1].text.split()[:24])
        self.assertEqual(chunks[1].text.split()[156:],chunks[2].text.split()[:24])
        self.assertTrue(all(c.word_count<=MAX_WORDS for c in chunks))

    def test_sections_never_overlap_each_other(self):
        chunks=build([Section("explanation","explanation","one two three"),
                      Section("distinction","distinction","four five six")])
        self.assertEqual(len(chunks),2)
        self.assertEqual([c.overlap_words for c in chunks],[0,0])
        self.assertEqual(chunks[1].text,"four five six")

    def test_context_and_hints_are_primary_only(self):
        chunks=build([Section("explanation","explanation","Erklärung"),
                      Section("distinction","distinction","Abgrenzung")])
        self.assertTrue(all(c.topic in c.retrieval_text and c.title in c.retrieval_text and c.section in c.retrieval_text for c in chunks))
        self.assertEqual(sum("German adjective endings" in c.retrieval_text for c in chunks),1)
        self.assertEqual(sum(bool(c.hint_status) for c in chunks),1)
        self.assertEqual(chunks[0].hint_status,"assistant_authored_unverified")

    def test_stable_ids_and_revision_changes(self):
        sections=[Section("explanation","explanation","Eine Erklärung.")]
        a=build(sections); b=build(sections)
        self.assertEqual([x.id for x in a],[x.id for x in b])
        c=build(sections,revision_hash=sha256(b"new revision").hexdigest())
        self.assertNotEqual(a[0].id,c[0].id)

    def test_provenance_report_is_complete_and_excludes_text(self):
        chunks=build([Section("explanation","explanation","Eine Erklärung.")])
        report=chunk_report(chunks)
        self.assertEqual(report["chunk_count"],1)
        row=report["records"][0]
        for field in ("parent_id","source_field","section_index","section_count",
                      "part_index","part_count","character_count","word_count",
                      "overlap_words","language","access","rights","origin",
                      "review_status","source_refs","locator","revision_hash",
                      "chunking_version"):
            self.assertIn(field,row)
        self.assertNotIn("text",row)
        self.assertEqual(report["hinted_chunk_ids"],[chunks[0].id])

    def test_tampered_metadata_changes_identity(self):
        original=build([Section("explanation","explanation","Eine Erklärung.")])[0]
        altered=build([Section("explanation","other_field","Eine Erklärung.")])[0]
        self.assertNotEqual(original.id,altered.id)

    def test_real_tokenizer_count_includes_prefix_and_special_tokens(self):
        class Tokenizer:
            def __call__(self,text,**kwargs):
                self.kwargs=kwargs
                return {"input_ids":[101]+text.split()+[102]}
        tokenizer=Tokenizer()
        count=validate_e5_input(tokenizer,"eins zwei",prefix="passage: ")
        self.assertEqual(count,5)
        self.assertFalse(tokenizer.kwargs["truncation"])

    def test_token_limit_fails_closed(self):
        class Tokenizer:
            def __call__(self,text,**kwargs):
                return {"input_ids":list(range(514))}
        with self.assertRaises(ValueError):
            validate_e5_input(Tokenizer(),"x")

    def test_batching_validates_all_inputs_before_inference(self):
        class Tokenizer:
            def __call__(self,text,**kwargs):
                return {"input_ids":[1,2]}
        class Encoder:
            def __init__(self): self.batches=[]
            def encode(self,texts):
                self.batches.append(texts)
                return [[1] for _ in texts]
        enc=Encoder()
        out=encode_in_batches(enc,["a","b","c"],tokenizer=Tokenizer(),batch_size=2)
        self.assertEqual(len(out),3)
        self.assertEqual([len(x) for x in enc.batches],[2,1])
        class LongTokenizer:
            def __call__(self,text,**kwargs): return {"input_ids":list(range(513))}
        enc=Encoder()
        with self.assertRaises(ValueError):
            encode_in_batches(enc,["ok","too long"],tokenizer=LongTokenizer(),batch_size=1)
        self.assertEqual(enc.batches,[])

if __name__=="__main__":
    unittest.main()
