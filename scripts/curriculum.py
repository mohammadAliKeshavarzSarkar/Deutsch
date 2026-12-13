from datetime import date,timedelta
def sessions(start,exam,availability):
    d=date.fromisoformat(start); end=date.fromisoformat(exam)
    if d>=end or not availability or any(type(k)!=int or k not in range(7) or type(v)!=int or v<=0 for k,v in availability.items()): raise ValueError("configuration")
    out=[]
    while d<end:
        if d.weekday() in availability: out.append((d.isoformat(),availability[d.weekday()]))
        d+=timedelta(days=1)
    return out
def allocate(minutes,weights):
    if type(minutes)!=int or minutes<0 or not weights or any(type(v)!=int or v<=0 for v in weights.values()): raise ValueError("budget")
    total=sum(weights.values())
    out={k:minutes*v//total for k,v in weights.items()}
    order=sorted(weights,key=lambda k:(-(minutes*weights[k]%total),k))
    for k in order[:minutes-sum(out.values())]: out[k]+=1
    return out


BASE_WEIGHTS = {"vocabulary":25,"grammar":25,"writing":15,"listening":15,"reading":10,"speaking":10}

def adaptive_allocate(minutes, evidence):
    """Allocate a weekly budget using reviewed evidence; heuristic, not proficiency."""
    if type(minutes) is not int or minutes < 0 or set(evidence)-set(BASE_WEIGHTS):
        raise ValueError("adaptive configuration")
    weights = BASE_WEIGHTS.copy()
    for skill, record in evidence.items():
        if record.get("reviewed") is not True:
            continue
        for key in ("recurring_errors","overdue","missing_tasks"):
            value = record.get(key,0)
            if type(value) is not int or value < 0:
                raise ValueError(key)
            weights[skill] += min(value,5)
        if "correct" in record or "total" in record:
            c,t=record.get("correct"),record.get("total")
            if type(c) is not int or type(t) is not int or not 0<=c<=t or t==0:
                raise ValueError("performance counts")
            weights[skill] += (10*(t-c))//t
    floor = min(15,minutes//len(weights))
    result = allocate(minutes-floor*len(weights),weights)
    return {k:v+floor for k,v in result.items()}


def textbook_plan(minutes, skill_evidence, topic_evidence, catalogue, limit=3):
    """Reserve inspection candidates within the adaptive grammar budget."""
    from textbook_retrieval import recommend
    allocation = adaptive_allocate(minutes, skill_evidence)
    candidates = recommend(catalogue, topic_evidence, allocation["grammar"], limit)
    reserved = sum(c["reserved_minutes"] for c in candidates)
    return dict(allocation=allocation, textbook_candidates=candidates,
                grammar_reserved_minutes=reserved,
                grammar_remaining_minutes=allocation["grammar"]-reserved,
                textbook_assignments=[])


def combined_textbook_plan(minutes, skill_evidence, grammar_evidence,
                           vocabulary_evidence, grammar_catalogue,
                           vocabulary_catalogue, limit=3):
    """Share one adaptive budget; candidates are inspection reservations only."""
    from vocabulary_retrieval import recommend
    plan = textbook_plan(minutes, skill_evidence, grammar_evidence,
                         grammar_catalogue, limit)
    budget = plan["allocation"]["vocabulary"]
    candidates = recommend(vocabulary_catalogue, vocabulary_evidence, budget, limit)
    reserved = sum(c["reserved_minutes"] for c in candidates)
    plan.update(vocabulary_candidates=candidates,
                vocabulary_reserved_minutes=reserved,
                vocabulary_remaining_minutes=budget-reserved)
    plan["remaining_allocation"] = plan["allocation"].copy()
    plan["remaining_allocation"]["grammar"] = plan["grammar_remaining_minutes"]
    plan["remaining_allocation"]["vocabulary"] = budget-reserved
    return plan
