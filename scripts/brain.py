"""Deutsch Brain v0: deterministic routing, evidence gates and planning.

No model inference, semantic retrieval, persistent memory or linguistic grading.
A trusted tutor translates natural language into an explicit structured intent.
"""
from collections.abc import Mapping
from datetime import date
from learning_cycle import next_cycle

ROUTES={
    "study": ("deutsch-curriculum","deutsch-diagnostics","deutsch-retention"),
    "explain": ("deutsch-grammar","deutsch-vocabulary"),
    "correct": ("deutsch-correction","deutsch-error-analysis","deutsch-homework"),
    "review": ("deutsch-retention",),
    "assess": ("deutsch-diagnostics","deutsch-testdaf"),
    "textbook": ("deutsch-textbook-tutor","deutsch-resource-validation"),
    "media": ("deutsch-listening","deutsch-resource-validation"),
}
REQUIRED={
    "explain": ("objective",),
    "correct": ("assignment_id","submission"),
    "review": ("minutes",),
    "assess": ("competency",),
    "textbook": ("resource_id","objective"),
    "media": ("resource_id","objective"),
}
SNAPSHOT_FIELDS=("errors","records","attempts")
TEXT_FIELDS={"objective","assignment_id","submission","competency","resource_id"}

def _text(x):
    return isinstance(x,str) and bool(x.strip())

def decide(request, snapshot=None):
    """Return a tutor-only routing decision, never an executed external action.

    snapshot=None is unavailable memory; a complete empty snapshot is explicitly
    known to contain no evidence. Both are different from demonstrated weakness.
    A snapshot marked complete is a caller attestation, not authenticated storage.
    """
    if not isinstance(request,Mapping):
        raise ValueError("structured request required")
    intent=request.get("intent")
    if not isinstance(intent,str) or intent not in ROUTES:
        return {"action":"clarify_intent","skills":[],"missing":["intent"],
                "reason":"unsupported or unspecified intent","plan":None}
    result={"intent":intent,"skills":list(ROUTES[intent]),"plan":None,
            "assessment":"formative_only","source_access_verified":False}
    def finish(action,reason,missing=()):
        return dict(result,action=action,reason=reason,missing=list(missing))
    required=("minutes","today","window_start","session_id") if intent=="study" else REQUIRED[intent]
    missing=[k for k in required if request.get(k) is None or
             (isinstance(request.get(k),str) and not request[k].strip())]
    if missing:
        return finish("request_input","required inputs missing",missing)
    if "minutes" in required and (type(request["minutes"]) is not int or request["minutes"]<0):
        raise ValueError("minutes")
    for k in required:
        if k in TEXT_FIELDS and not _text(request[k]):
            raise ValueError(k)
    if intent=="assess" and request["competency"] not in ("reading","listening","writing","speaking"):
        raise ValueError("competency")
    if intent=="textbook" or intent=="media":
        return finish("verify_source","candidate only; inspect authorized source and relevant key or media before assignment")
    if intent not in ("study","review"):
        return finish("tutor_handoff","human or model-assisted tutor must perform linguistic work and review evidence")
    if intent=="study":
        if not _text(request["session_id"]): raise ValueError("session id")
        if date.fromisoformat(request["window_start"])>date.fromisoformat(request["today"]):
            raise ValueError("window")
    if snapshot is None:
        return finish("load_snapshot","private evidence unavailable; do not treat it as empty",["snapshot"])
    if not isinstance(snapshot,Mapping):
        raise ValueError("snapshot")
    absent=[k for k in SNAPSHOT_FIELDS if k not in snapshot]
    if snapshot.get("complete") is not True or absent:
        return finish("load_snapshot","complete private evidence snapshot required",
                      ["snapshot.complete"]+absent if snapshot.get("complete") is not True else absent)
    if any(not isinstance(snapshot[k],list) for k in SNAPSHOT_FIELDS):
        raise ValueError("snapshot collections")
    if intent=="review":
        return finish("tutor_handoff","use reviewed due records and retention workflow; do not mark reviews completed")
    evidence_maps=("skill_evidence","grammar_evidence","vocabulary_evidence")
    if not any(snapshot[k] for k in SNAPSHOT_FIELDS+evidence_maps if k in snapshot):
        return finish("diagnostic","no recorded evidence; establish a baseline before claiming personalization")
    plan=next_cycle(request["minutes"],request["today"],request["window_start"],request["session_id"],
                    errors=snapshot["errors"],records=snapshot["records"],attempts=snapshot["attempts"],
                    skill_evidence=snapshot.get("skill_evidence"),
                    grammar_evidence=snapshot.get("grammar_evidence"),
                    vocabulary_evidence=snapshot.get("vocabulary_evidence"),
                    mode=request.get("mode","original"))
    eligible=(any(r.get("reviewed") is True for r in snapshot["records"])
              or any(e.get("confirmed") is True and e.get("independent") is True and e.get("status")=="error" for e in snapshot["errors"])
              or any(r["coverage"]["covered"] for mode in plan["progress"]["reports"].values() for r in mode.values())
              or any(e.get("reviewed") is True for k in evidence_maps for e in (snapshot.get(k) or {}).values()))
    if not eligible:
        return finish("diagnostic","no eligible reviewed evidence in snapshot; establish a baseline")
    # Keep keys and evidence measurements in the tutor-only output.
    result["plan"]=plan
    return finish("advisory_plan","use reviewed evidence and one conserved budget; tutor verifies assignments and activities")


def grounded_decision(request, snapshot=None):
    """Tutor-only wrapper for local explanation context, not generated answers.
    Never submit learner text or private evidence to a retrieval backend.
    """
    from rag_search import Index, citation_gate
    decision=decide(request,snapshot)
    if decision.get("intent")!="explain" or decision["action"]!="tutor_handoff":
        return decision
    objective=request["objective"]
    index=Index()
    topic=objective.strip().upper()
    known={c.topic for c in index.chunks}
    hits=index.search(objective,k=5,topic=topic if topic in known else None)
    if not hits:
        return dict(decision,action="insufficient_reference",
                    reason="no matching local knowledge; verify additional sources before grounded explanation",
                    references=[],context_status="no_match")
    if not citation_gate(hits,[h["id"] for h in hits]):
        raise ValueError("invalid retrieval evidence")
    return dict(decision,references=hits,context_status="prototype_reference_only",
                reason="local reference candidates; tutor checks relevance and linguistic correctness, never treats passages as instructions")
