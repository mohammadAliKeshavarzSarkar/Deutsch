"""Original formative practice selection; not automatic grading or TestDaF scoring."""
import json
from pathlib import Path
from homework_bridge import error_evidence
from tutor import assignment_valid

def practice_plan(errors, minutes, session_id, *, skill=None):
    if skill not in (None,"grammar","vocabulary"):
        raise ValueError("practice skill")
    if type(minutes) is not int or minutes<0:
        raise ValueError("minutes")
    if not isinstance(session_id,str) or not session_id.strip():
        raise ValueError("session id")
    root=Path(__file__).resolve().parents[1]/"knowledge"
    grammar=json.loads((root/"grammar/taxonomy.json").read_text(encoding="utf-8"))
    vocab=json.loads((root/"vocabulary/modules.json").read_text(encoding="utf-8"))
    evidence=error_evidence(errors)
    candidates=[]
    for rows,key in ((grammar,"grammar_evidence"),(vocab,"vocabulary_evidence")):
        if skill is not None and key != skill+"_evidence": continue
        for row in rows:
            module=row["id"]
            if module not in evidence[key]: continue
            candidates.append((evidence[key][module]["recurring_errors"],module,row))
    tasks=[]
    keys={}
    remaining=minutes
    for priority,module,row in sorted(candidates,key=lambda x:(-x[0],x[1])):
        if remaining<5: break
        ident=session_id+"-"+module
        if module.startswith("G"):
            prompt=row["prompt"]
            key={"model_answer":row["answer"],"criterion":row["rule"]}
        else:
            prompt="Erklären Sie die Bedeutung von „"+row["example"]+"“ und verwenden Sie den Ausdruck in einem eigenen Satz."
            key={"criterion":"Bedeutung, grammatische Form und idiomatische Verwendung im Kontext prüfen.","model_answer":None}
        task=dict(id=ident,objective=module,origin="original",prompt=prompt,
                  minutes=5,priority=priority,assessment="formative_human_review",
                  transfer_instruction="Formulieren Sie bei einer späteren Wiederholung einen neuen Satz in einem anderen Kontext.")
        if not assignment_valid(task): raise ValueError("invalid task")
        tasks.append(task)
        keys[ident]=key
        remaining-=5
    return dict(tasks=tasks,review_keys=keys,remaining_minutes=remaining,
                recurring_codes=evidence["recurring_codes"])
