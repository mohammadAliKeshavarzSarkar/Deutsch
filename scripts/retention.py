"""Deterministic review heuristic, not a validated memory model."""
from datetime import date, timedelta
INTERVALS=(1,3,7,14,28)
def review(record, rating, today, study_days=(2,3,4,5)):
    if rating not in ("again","hard","good","easy"): raise ValueError("rating")
    if not study_days or any(d not in range(7) for d in study_days): raise ValueError("study days")
    today=date.fromisoformat(today)
    r=dict(record)
    if r.get("last_review") and date.fromisoformat(r["last_review"])>today: raise ValueError("review chronology")
    if r.get("last_review")==today.isoformat() and rating in ("good","easy"): return r
    stage=r.get("stage",-1)
    if type(stage) is not int or not -1<=stage<5: raise ValueError("stage")
    if rating=="again":
        stage=0
        r["state"]="vergessen" if r.get("prior_learning") else "unbekannt"
        r["lapses"]=r.get("lapses",0)+1
        r["streak"]=0
    elif rating=="hard":
        stage=max(0,stage-1)
        r["state"]="passiv"
        r["streak"]=0
    else:
        stage=min(4,max(0,stage+(2 if rating=="easy" else 1)))
        r["streak"]=r.get("streak",0)+1
        r["state"]="aktiv"
        # A self-rating or legacy boolean alone cannot establish mastery.
        r["delayed_transfer_verified"]=False
        r["prior_learning"]=True
    if rating in ("again","hard"): r["delayed_transfer_verified"]=False
    due=today+timedelta(days=INTERVALS[stage])
    while due.weekday() not in study_days: due+=timedelta(days=1)
    r.update(stage=stage,last_review=today.isoformat(),due=due.isoformat())
    return r
def queue(records,today,limit):
    if limit<0: raise ValueError("limit")
    date.fromisoformat(today)
    return sorted((r for r in records if r["due"]<=today),key=lambda r:(r["due"],-r.get("lapses",0),r["id"]))[:limit]


def transfer_review(record, initial, transfer, today, study_days=(2,3,4,5)):
    """Apply a reviewer-attested delayed transfer; seven days is a local heuristic.

    Both events refer to the same retention item. Review attestations must come
    from a trusted reviewer; this function does not grade language or authenticate
    reviewers. Keep source evidence privately. Ordinary reviews cannot set mastery.
    """
    day=date.fromisoformat(today)
    ident=record.get("id")
    module=record.get("module")
    if record.get("reviewed") is not True or not all(isinstance(x,str) and x.strip() for x in (ident,module)):
        raise ValueError("reviewed retention item required")
    for event in (initial,transfer):
        if event.get("item_id")!=ident or event.get("module")!=module:
            raise ValueError("transfer item mismatch")
        if not all(event.get(k) is True for k in ("reviewed","independent","unaided","correct")):
            raise ValueError("transfer requires reviewed independent unaided success")
        if not all(isinstance(event.get(k),str) and event[k].strip() for k in ("assignment_id","context")):
            raise ValueError("transfer provenance")
    if initial["assignment_id"]==transfer["assignment_id"] or initial["context"].strip().casefold()==transfer["context"].strip().casefold() or transfer.get("novel_context_verified") is not True:
        raise ValueError("new assignment and context required")
    start=date.fromisoformat(initial["date"])
    end=date.fromisoformat(transfer["date"])
    last=date.fromisoformat(record["last_review"])
    due=date.fromisoformat(record["due"])
    if end!=day or (end-start).days<7 or not start<=last<end or due>end:
        raise ValueError("delayed transfer chronology")
    result=review(record,"good",today,study_days)
    if result["stage"]>=2 and result["streak"]>=2:
        result["delayed_transfer_verified"]=True
        result["state"]="gefestigt"
    return result
