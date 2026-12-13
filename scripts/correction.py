"""Validate reviewed linguistic annotations; never infer correctness automatically."""
import json
from pathlib import Path

def correction_report(assignment_id, submission, annotations, independent=False):
    if not isinstance(assignment_id,str) or not assignment_id.strip():
        raise ValueError("assignment id")
    if not isinstance(submission,str) or not submission.strip():
        raise ValueError("submission")
    if type(independent) is not bool:
        raise ValueError("independence")
    codes={r["code"] for r in json.loads((Path(__file__).resolve().parents[1]/
        "knowledge/tutor/error-map.json").read_text(encoding="utf-8"))}
    feedback=[]
    evidence=[]
    seen=set()
    for a in annotations:
        start,end=a.get("start"),a.get("end")
        if type(start) is not int or type(end) is not int or not 0<=start<end<=len(submission):
            raise ValueError("span")
        if a.get("original")!=submission[start:end]:
            raise ValueError("original span mismatch")
        status=a.get("status")
        if status not in ("error","style","acceptable","uncertain"):
            raise ValueError("status")
        if type(a.get("confirmed")) is not bool:
            raise ValueError("confirmation")
        if not isinstance(a.get("explanation"),str) or not a["explanation"].strip():
            raise ValueError("explanation")
        if status in ("error","style"):
            if not isinstance(a.get("replacement"),str) or a["replacement"]==a["original"]:
                raise ValueError("replacement")
        if status=="error" and a.get("topic") not in codes:
            raise ValueError("topic")
        ident=(start,end,status,a.get("topic"))
        if ident in seen: raise ValueError("duplicate annotation")
        seen.add(ident)
        feedback.append(dict(a))
        if status=="error" and a["confirmed"] is True and independent:
            evidence.append(dict(assignment_id=assignment_id,topic=a["topic"],
                confirmed=True,independent=True,status="error"))
    return dict(assignment_id=assignment_id,feedback=feedback,error_evidence=evidence,
                assessment="formative_review",mastery_verified=False)
