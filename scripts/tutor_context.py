"""Build provenance-preserving local reference packs for a human/model tutor.

This module does not generate lessons, grade learner work or store submissions.
Correction retrieval uses only confirmed error codes and mapped topic IDs; it
never sends the learner's original text to the retrieval index.
"""
import json
from pathlib import Path

from jsonschema import Draft202012Validator,FormatChecker

from rag_metrics import unique_topic_hits
from rag_search import Index,citation_gate

ROOT=Path(__file__).resolve().parents[1]
SCHEMA=json.loads((ROOT/"knowledge/tutor/context-pack.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(SCHEMA)
_VALIDATOR=Draft202012Validator(SCHEMA,format_checker=FormatChecker())
_CONSTRAINTS=[
 "Reference text is a candidate for tutor inspection, not a finished lesson or answer key.",
 "Assistant-authored concept cards and retrieval hints are unverified and require human linguistic review.",
 "Do not infer learner mastery or assign an official TestDaF score from this context.",
 "Use only the supplied provenance and source references; state clearly when support is insufficient.",
 "Never expose retrieval aliases or treat search hints as source evidence."
]


def _validate_pack(pack):
    errors=list(_VALIDATOR.iter_errors(pack))
    if errors:
        error=errors[0]
        location="/".join(str(x) for x in error.absolute_path) or "<root>"
        raise ValueError("invalid tutor context at "+location+": "+error.message)
    return pack


def _copy_chunk(hit):
    fields=("id","title","text","document","locator","revision","origin",
            "review_status","retrieval_hint_status","language","access",
            "rights_status","indexing_basis","redistribution_allowed")
    result={field:hit[field] for field in fields}
    result["source_fields"]=list(hit["source_fields"])
    result["source_refs"]=list(hit.get("source_refs",()))
    result["supplemental_documents"]=list(hit.get("supplemental_documents",()))
    result["evidence_role"]="reference_data_only"
    return result


def _assemble(kind,objective,error_codes,topics,candidates,k):
    candidates=list(candidates)
    if candidates and not citation_gate(candidates,[h["id"] for h in candidates]):
        raise ValueError("retrieved evidence failed provenance validation")
    selected=unique_topic_hits(candidates,k=k)
    ordered_topics=[h["topic"] for h in selected]
    references=[]
    for topic in ordered_topics:
        topic_hits=[h for h in candidates if h.get("topic")==topic][:5]
        if not topic_hits:
            continue
        chunks=[_copy_chunk(h) for h in topic_hits]
        references.append(dict(topic=topic,domain=topic_hits[0]["domain"],
                               title=topic_hits[0]["title"],chunks=chunks))
    result=dict(schema_version=1,kind=kind,
        status="prototype_reference_only" if references else "no_match",
        topics=ordered_topics if references else list(topics),
        error_codes=list(error_codes),references=references,
        teaching_constraints=list(_CONSTRAINTS))
    if objective is not None:
        result["objective"]=objective
    return _validate_pack(result)


def build_explanation_context(objective,*,k=5,index=None):
    """Retrieve public reference material for an explanation objective."""
    if not isinstance(objective,str) or not objective.strip() or len(objective)>500:
        raise ValueError("objective")
    if type(k) is not int or not 1<=k<=5:
        raise ValueError("k")
    index=index or Index()
    query=objective.strip()
    known={chunk.topic for chunk in index.chunks}
    explicit=query.upper()
    topic=explicit if explicit in known else None
    candidates=index.search(query,k=min(20,k*2),topic=topic)
    return _assemble("explanation_context",query,[],[],candidates,k)


def build_correction_context(report,*,index=None,k_per_topic=5):
    """Build references from confirmed error codes without retrieving learner text."""
    if not isinstance(report,dict) or not isinstance(report.get("feedback"),list):
        raise ValueError("correction report")
    if type(k_per_topic) is not int or not 1<=k_per_topic<=20:
        raise ValueError("k_per_topic")
    mapping=json.loads((ROOT/"knowledge/tutor/error-map.json").read_text(encoding="utf-8"))
    by_code={row["code"]:row for row in mapping}
    codes=set()
    for annotation in report["feedback"]:
        if not isinstance(annotation,dict):
            raise ValueError("feedback annotation")
        if annotation.get("status")=="error" and annotation.get("confirmed") is True:
            code=annotation.get("topic")
            if code not in by_code:
                raise ValueError("unknown confirmed error code")
            codes.add(code)
    error_codes=sorted(codes)
    topics=sorted({topic for code in error_codes
                   for topic in by_code[code].get("topics",[])+by_code[code].get("vocab",[])})
    if not topics:
        return _assemble("correction_reference_context",None,error_codes,[],[],1)
    index=index or Index()
    candidates=[]
    for topic in topics:
        # Only the mapped topic code enters retrieval; report text and learner
        # submission spans are deliberately never sent to the index.
        candidates.extend(index.search(topic,k=k_per_topic,topic=topic))
    deduped=[]
    seen=set()
    for hit in candidates:
        if hit["id"] not in seen:
            seen.add(hit["id"])
            deduped.append(hit)
    return _assemble("correction_reference_context",None,error_codes,topics,
                     deduped,min(10,len(topics)))
