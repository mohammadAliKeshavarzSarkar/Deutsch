"""Compose reviewed evidence into one advisory budget; no private persistence."""
from datetime import date
import json
from pathlib import Path
from homework_bridge import homework_plan
from progress import progress, coverage_priorities
from practice_engine import practice_plan
from retention import queue

def next_cycle(minutes, today, window_start, session_id, *, errors, records,
               attempts, skill_evidence=None, grammar_evidence=None,
               vocabulary_evidence=None, limit=3, mode="original"):
    """Reserve textbook inspection, due review and original practice once.

    All evidence snapshots are supplied by a trusted reviewer. Three minutes per
    review and five per original task are provisional planning estimates.
    No textbook activation, automatic grading, score prediction or persistence.
    """
    if not isinstance(session_id,str) or not session_id.strip():
        raise ValueError("session id")
    if mode not in ("original","official_practice"):
        raise ValueError("mode")
    errors,records,attempts=list(errors),list(records),list(attempts)
    day=date.fromisoformat(today)
    if any(date.fromisoformat(r["date"])>day for r in attempts):
        raise ValueError("future attempt")
    if any(r.get("last_review") and date.fromisoformat(r["last_review"])>day for r in records):
        raise ValueError("future review")
    snapshot=progress(attempts,window_start,today)
    skills={k:dict(v) for k,v in (skill_evidence or {}).items()}
    for skill,evidence in coverage_priorities(snapshot,mode).items():
        prior=skills.get(skill,{})
        skills[skill]=dict(prior) if prior.get("reviewed") is True else {}
        skills[skill].update(evidence)
    root=Path(__file__).resolve().parents[1]/"textbooks/chapter-mappings"
    g=json.loads((root/"grammar-catalogue.json").read_text(encoding="utf-8"))
    v=json.loads((root/"vocabulary-catalogue.json").read_text(encoding="utf-8"))
    plan=homework_plan(minutes,records,today,g,v,skills,
                      grammar_evidence or {},vocabulary_evidence or {},errors,limit)
    remaining=plan["remaining_allocation"].copy()
    due_reviews={}
    deferred_reviews={}
    tasks=[]
    keys={}
    for skill in ("grammar","vocabulary"):
        eligible=[r for r in records if r.get("reviewed") is True and r.get("kind")==skill]
        due=queue(eligible,today,len(eligible))
        count=min(len(due),remaining[skill]//3)
        due_reviews[skill]=[{"id":r["id"],"module":r["module"],"minutes":3} for r in due[:count]]
        deferred_reviews[skill]=len(due)-count
        remaining[skill]-=3*count
        practice=practice_plan(errors,remaining[skill],session_id,skill=skill)
        remaining[skill]=practice["remaining_minutes"]
        tasks.extend(practice["tasks"])
        keys.update(practice["review_keys"])
    return {"date":today,"session_id":session_id,"budget_minutes":minutes,
            "progress":snapshot,"planning_mode":mode,"allocation":plan["allocation"],
            "grammar_candidates":plan["textbook_candidates"],
            "vocabulary_candidates":plan["vocabulary_candidates"],
            "inspection_minutes":{"grammar":plan["grammar_reserved_minutes"],
                                  "vocabulary":plan["vocabulary_reserved_minutes"]},
            "due_reviews":due_reviews,"deferred_reviews":deferred_reviews,
            "tasks":tasks,"review_keys":keys,"remaining_allocation":remaining,
            "textbook_assignments":[],"assessment":"formative_only"}
