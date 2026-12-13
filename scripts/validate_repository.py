"""Repository checks. Run with python scripts/validate_repository.py."""
import json, re
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
def load(p):
    return json.loads((ROOT/p).read_text(encoding="utf-8"))
def require(condition, message):
    if not condition: raise ValueError(message)
def validate():
    for p in ROOT.rglob("*.json"):
        if ".git" not in p.parts: json.loads(p.read_text(encoding="utf-8"))
    refs=0
    for p in (ROOT/"skills").glob("*/SKILL.md"):
        for ref in re.findall(r"(?:\.\./)+[\w./-]+\.(?:md|json|py)",p.read_text(encoding="utf-8")):
            target=(p.parent/ref).resolve()
            require(target.is_relative_to(ROOT) and target.is_file(),str(p)+": "+ref)
            refs+=1
    g=load("knowledge/grammar/taxonomy.json")
    v=load("knowledge/vocabulary/modules.json")
    e=load("knowledge/tutor/error-map.json")
    gm={x["id"]:x for x in g}; vs={x["id"] for x in v}
    require(len(gm)==len(g) and len(vs)==len(v),"duplicate module")
    done=set()
    def visit(i, active):
        require(i in gm and i not in active,"invalid prerequisite: "+i)
        if i in done: return
        for j in gm[i]["requires"]: visit(j,active|{i})
        done.add(i)
    for i in gm: visit(i,set())
    require({i for x in e for i in x["topics"]}==set(gm),"grammar routing coverage")
    require(all(i in vs for x in e for i in x["vocab"]),"vocabulary routing")
    catalogue=load("textbooks/chapter-mappings/grammar-catalogue.json")
    chapters=catalogue["chapters"]
    require(len(chapters)==88 and {c["chapter"] for c in chapters}==set(range(1,89)),"grammar catalogue chapter coverage")
    require(all(c["id"]==f'GA-{c["chapter"]:03d}' and c["locators"] for c in chapters),"grammar catalogue identity or locators")
    require(all(c["grammar_modules"] and len(set(c["grammar_modules"]))==len(c["grammar_modules"]) and set(c["grammar_modules"])<=set(gm) for c in chapters),"grammar catalogue module references")
    require({m for c in chapters for m in c["grammar_modules"]}==set(gm),"grammar catalogue module coverage")
    require(all(c["runtime_ready"] is False for c in chapters),"provisional catalogue must not authorize assignments")
    require(all(c[k] is False for c in chapters for k in ("page_inspected","key_inspected","edition_confirmed","authorized_access")),"provisional catalogue attestation")
    require(all(c["selection_status"]==("provisional" if c["proposed_exercises"] else "pending") for c in chapters),"grammar catalogue selection status")
    for c in chapters:
        duration=c["duration_estimate_minutes"]
        low,high=duration["min"],duration["max"]
        require(type(low) is int and type(high) is int and 0<low<=high<=60,"grammar duration estimate")
    for chapter in chapters:
        duration=chapter["duration_estimate_minutes"]
        low, high=duration["min"], duration["max"]
        require(type(low) is int and type(high) is int and 0<low<=high,"grammar catalogue duration")
    vocabulary_catalogue=load("textbooks/chapter-mappings/vocabulary-catalogue.json")
    packages=vocabulary_catalogue["packages"]
    topics=("11","12","13","21","22","23","24","25","31","32","33","34","35","41")
    require(len(packages)==42 and {p["id"] for p in packages}==
            {f"US-{t}-{s}" for t in topics for s in "ABC"},"vocabulary package coverage")
    require(vocabulary_catalogue["isbn"] is None,"unconfirmed vocabulary ISBN")
    for p in packages:
        require(p["topic"]==p["id"][3]+"."+p["id"][4],"vocabulary topic identity")
        require(p["printed_exercises"].strip() and p["objective"].strip(),"vocabulary locators")
        require(p["vocabulary_modules"] and set(p["vocabulary_modules"])<=set(vs),"vocabulary module references")
        require(all(p[k] is False for k in ("runtime_ready","edition_confirmed","authorized_access","key_inspected")),"vocabulary attestation")
        low,high=(p["duration_estimate_minutes"][k] for k in ("min","max"))
        require(type(low) is int and type(high) is int and 0<low<=high<=60,"vocabulary duration")
    import hashlib
    source=(ROOT/vocabulary_catalogue["source_register"]).resolve()
    require(source.is_relative_to(ROOT) and source.is_file(),"vocabulary source register")
    raw=source.read_bytes().replace(b"\r\n",b"\n")
    require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==vocabulary_catalogue["source_blob"],"stale vocabulary catalogue")
    from rag_corpus import load_corpus
    corpus=load_corpus()
    concept_chunks=[x for x in corpus if x.parent_id.startswith("grammar:concept:")]
    concept_parents={x.parent_id for x in concept_chunks}
    require(len(concept_parents)==12 and len(concept_chunks)==48 and all(x.source_refs and x.review_status=="needs_human_review" for x in concept_chunks),"grammar concept-card review/provenance")
    require(all(x.chunk_count==4 for x in concept_chunks),"concept-card section chunk coverage")
    require(all(len(set(x.source_refs))==len(x.source_refs) for x in concept_chunks),"duplicate concept-card source reference")
    from rag_chunk_audit import audit_corpus
    chunk_audit=audit_corpus()
    require(chunk_audit["chunk_count"]==81 and chunk_audit["topic_count"]==33 and chunk_audit["topic_retrieval_count"]==33 and chunk_audit["concept_card_count"]==12,"retrieval chunk audit")
    retrieval_hints=load("knowledge/retrieval/topic-enrichment.json")
    from tutor_context import build_explanation_context
    tutor_context_fixture=build_explanation_context("G02")
    require(len(retrieval_hints["topics"])==len(g)+len(v),"retrieval hint topic coverage")
    for path, records in [
        ("knowledge/lexicon/entry.schema.json",load("knowledge/lexicon/examples.json")),
        ("knowledge/retention/private-record.schema.json",[dict(id="fixture",kind="grammar",state="aktiv",stage=0,due="2026-12-17")]),
        ("knowledge/retention/snapshot.schema.json",[dict(
            schema_version=1,snapshot_id="11111111-1111-4111-8111-111111111111",
            revision=1,created_at="2026-12-13T12:00:00Z",updated_at="2026-12-13T12:00:00Z",
            complete=True,errors=[],records=[],attempts=[],skill_evidence={},
            grammar_evidence={},vocabulary_evidence={})]),
        ("knowledge/tutor/context-pack.schema.json",[tutor_context_fixture])]:
        schema=load(path)
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema,format_checker=FormatChecker())
        for record in records: validator.validate(record)
    return dict(references=refs,grammar=len(g),vocabulary=len(v),schemas=4,vocabulary_packages=len(packages),retrieval_chunks=len(corpus),retrieval_topics=chunk_audit["topic_count"],topic_retrievals=chunk_audit["topic_retrieval_count"],concept_cards=len(concept_parents),hint_carriers=chunk_audit["hint_carriers"],chunking_version=chunk_audit["chunking_version"])
if __name__=="__main__": print(validate())
