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
        # Mastery requires independently recorded delayed transfer evidence.
        if r.get("delayed_transfer_verified") and r["streak"]>=2 and stage>=2:
            r["state"]="gefestigt"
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
