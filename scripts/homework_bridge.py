"""Convert independently confirmed recurring errors into advisory evidence."""
from tutor import recurring
from collections import Counter
from pathlib import Path
import json

def error_evidence(errors, mapping=None):
    if mapping is None:
        mapping=json.loads((Path(__file__).resolve().parents[1]/"knowledge/tutor/error-map.json").read_text(encoding="utf-8"))
    index={row["code"]:row for row in mapping}
    if len(index)!=len(mapping):
        raise ValueError("duplicate error code")
    eligible=[]
    for e in errors:
        if e.get("confirmed") is True and e.get("independent") is True and e.get("status")=="error":
            if e.get("topic") not in index:
                raise ValueError("unknown error topic")
            if not isinstance(e.get("assignment_id"),str) or not e["assignment_id"].strip():
                raise ValueError("assignment id")
            eligible.append(e)
    codes=recurring(eligible)
    g,v=Counter(),Counter()
    skill=Counter()
    for code in codes:
        row=index[code]
        g.update(set(row["topics"]))
        v.update(set(row["vocab"]))
        if row["topics"]: skill["grammar"]+=1
        if row["vocab"]: skill["vocabulary"]+=1
    def records(counts):
        return {k:{"reviewed":True,"recurring_errors":n} for k,n in sorted(counts.items())}
    return dict(recurring_codes=codes,skill_evidence=records(skill),
                grammar_evidence=records(g),vocabulary_evidence=records(v))

def merge_error_evidence(performance, errors):
    """Replace stale recurrence counts using a complete reviewed error snapshot."""
    result={k:{a:b for a,b in v.items() if a!="recurring_errors"}
            for k,v in performance.items() if v.get("reviewed") is True}
    for k,v in errors.items():
        result.setdefault(k,{"reviewed":True})["recurring_errors"]=v["recurring_errors"]
    return result

def homework_plan(minutes, records, today, grammar_catalogue, vocabulary_catalogue,
                  skill_evidence, grammar_evidence, vocabulary_evidence, errors, limit=3):
    from retention_bridge import integrated_plan
    e=error_evidence(errors)
    skills=merge_error_evidence({k:v for k,v in skill_evidence.items() if k in ("grammar","vocabulary")},e["skill_evidence"])
    skills.update({k:dict(v) for k,v in skill_evidence.items() if k not in ("grammar","vocabulary")})
    return integrated_plan(minutes,records,today,grammar_catalogue,vocabulary_catalogue,
        skills,merge_error_evidence(grammar_evidence,e["grammar_evidence"]),
        merge_error_evidence(vocabulary_evidence,e["vocabulary_evidence"]),limit)
