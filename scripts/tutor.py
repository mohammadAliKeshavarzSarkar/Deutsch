"""Metadata and recurrence checks; no automated linguistic grading."""
def isbn13_valid(value):
    return isinstance(value,str) and len(value)==13 and value.isascii() and value.isdigit() and value.startswith(("978","979")) and sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(value))%10==0

def textbook_score_ready(a):
    return assignment_valid(a) and a.get("origin")=="textbook" and a.get("key_status") in ("publisher_verified","independent_reviewed") and a.get("key_inspected") is True and isinstance(a.get("key_locator"),str) and bool(a["key_locator"].strip())

def assignment_valid(a):
    if not all(isinstance(a.get(k),str) and a[k].strip() for k in ("id","objective","prompt")): return False
    if a.get("origin")=="original": return True
    if a.get("origin")!="textbook": return False
    return (a.get("page_inspected") is True and a.get("edition_confirmed") is True
            and a.get("authorized_access") is True and isbn13_valid(a.get("isbn"))
            and a.get("key_status") in ("unavailable","publisher_verified","independent_reviewed")
            and all(isinstance(a.get(k),str) and a[k].strip() for k in ("edition","page","exercise","evidence")))
def recurring(errors):
    groups={}
    for e in errors:
        if e.get("confirmed") is True and e.get("independent") is True and e.get("status")=="error":
            groups.setdefault(e["topic"],set()).add(e["assignment_id"])
    return sorted(k for k,v in groups.items() if len(v)>=2)
