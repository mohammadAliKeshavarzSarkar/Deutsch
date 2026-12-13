"""Metadata and recurrence checks; no automated linguistic grading."""
def assignment_valid(a):
    if not all(isinstance(a.get(k),str) and a[k].strip() for k in ("id","objective","prompt")): return False
    if a.get("origin")=="original": return True
    if a.get("origin")!="textbook": return False
    return a.get("page_inspected") is True and all(isinstance(a.get(k),str) and a[k].strip() for k in ("isbn","page","exercise","evidence","key_status"))
def recurring(errors):
    groups={}
    for e in errors:
        if e.get("confirmed") is True and e.get("independent") is True and e.get("status")=="error":
            groups.setdefault(e["topic"],set()).add(e["assignment_id"])
    return sorted(k for k,v in groups.items() if len(v)>=2)
