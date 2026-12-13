"""Coverage only; no proficiency prediction."""
def coverage(records, expected):
    expected=set(expected)
    observed={r["task"] for r in records if r.get("independent") is True and r.get("timed") is True and r.get("evidence_reviewed") is True and r.get("task") in expected}
    return {"covered":len(observed),"total":len(expected),"missing":sorted(expected-observed)}
def accuracy(correct,total,key_verified):
    if key_verified is not True: return None
    if type(correct) is not int or type(total) is not int or not 0<=correct<=total or total==0: raise ValueError("counts")
    return correct/total
