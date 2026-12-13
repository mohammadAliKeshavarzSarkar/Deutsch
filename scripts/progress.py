"""Private formative progress snapshots, never TDN or CEFR predictions."""
from datetime import date
from competence import coverage, accuracy

TASKS={skill:tuple(f"{prefix}{i:02d}" for i in range(1,n+1))
       for skill,prefix,n in (("reading","L",7),("listening","H",7),
                              ("writing","W",2),("speaking","S",7))}
DIMENSIONS={"task_fulfillment","completeness","structure","source_fidelity",
            "vocabulary","grammar","comprehensibility"}
ORAL={"fluency","pronunciation"}

def progress(records, start, end):
    """Inclusive date window; latest eligible attempt per task and mode.
    Repeated attempts are not pooled. Evidence flags are reviewer attestations.
    Original practice and official practice remain separate.
    """
    first,last=date.fromisoformat(start),date.fromisoformat(end)
    if first>last: raise ValueError("window")
    known={t:s for s,ts in TASKS.items() for t in ts}
    seen=set()
    latest={}
    dates=set()
    for r in records:
        ident=r.get("id")
        if not isinstance(ident,str) or not ident.strip() or ident in seen:
            raise ValueError("attempt id")
        seen.add(ident)
        task=r.get("task")
        mode=r.get("mode")
        if task not in known or mode not in ("original","official_practice"):
            raise ValueError("task or mode")
        day=date.fromisoformat(r["date"])
        if not first<=day<=last: continue
        if not all(r.get(k) is True for k in ("independent","timed","evidence_reviewed")):
            continue
        skill=known[task]
        if skill in ("listening","speaking") and r.get("audio_reviewed") is not True:
            continue
        key=(mode,task)
        # Multiple same-day attempts require an explicit ordering, not ID inference.
        dated_key=(mode,task,day)
        if dated_key in dates:
            raise ValueError("ambiguous same-day attempts")
        dates.add(dated_key)
        if key not in latest or day>date.fromisoformat(latest[key]["date"]):
            latest[key]=r
    reports={}
    for mode in ("original","official_practice"):
        reports[mode]={}
        for skill,tasks in TASKS.items():
            selected=[latest[mode,t] for t in tasks if (mode,t) in latest]
            measurements={}
            for r in selected:
                task=r["task"]
                if skill in ("reading","listening"):
                    value=accuracy(r.get("correct"),r.get("total"),r.get("key_verified"))
                    if value is not None:
                        if not isinstance(r.get("evidence_ref"),str) or not r["evidence_ref"].strip():
                            raise ValueError("key evidence reference")
                        measurements[task]={"correct":r["correct"],"total":r["total"],"accuracy":value}
                else:
                    rubric=r.get("rubric",{})
                    allowed=DIMENSIONS|(ORAL if skill=="speaking" else set())
                    if set(rubric)-allowed: raise ValueError("rubric dimension")
                    values={}
                    for dim,entry in rubric.items():
                        if entry is None: continue
                        score=entry.get("score")
                        if type(score) is not int or not 0<=score<=3:
                            raise ValueError("rubric score")
                        if not isinstance(entry.get("evidence"),str) or not entry["evidence"].strip():
                            raise ValueError("rubric evidence")
                        values[dim]=score
                    if values: measurements[task]=values
            reports[mode][skill]={"coverage":coverage(selected,tasks),
                "measured_tasks":len(measurements),"measurements":measurements}
    return {"start":start,"end":end,"reports":reports,
            "assessment":"formative_only","official_score":None}

def coverage_priorities(snapshot, mode="original"):
    """Advisory curriculum inputs; gaps denote missing evidence, not weakness."""
    return {skill:{"reviewed":True,"missing_tasks":len(report["coverage"]["missing"])}
            for skill,report in snapshot["reports"][mode].items()}
