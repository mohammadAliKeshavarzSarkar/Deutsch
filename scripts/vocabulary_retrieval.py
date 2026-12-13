"""Read-only vocabulary homework recommendations; never assignment authorization."""
from collections.abc import Mapping

def recommend(catalogue, evidence, minutes, limit=3):
    if type(minutes) is not int or minutes < 0 or type(limit) is not int or limit < 0:
        raise ValueError("invalid budget or limit")
    if not isinstance(evidence, Mapping):
        raise ValueError("invalid evidence")
    valid = {f"V{i:02d}" for i in range(1, 16)}
    weights = {}
    for module, record in evidence.items():
        if module not in valid or not isinstance(record, Mapping):
            raise ValueError("invalid module evidence")
        if record.get("reviewed") is not True:
            continue
        weight = 0
        for key in ("recurring_errors", "overdue"):
            n = record.get(key, 0)
            if type(n) is not int or n < 0:
                raise ValueError(key)
            weight += min(n, 5)
        if "correct" in record or "total" in record:
            c, t = record.get("correct"), record.get("total")
            if type(c) is not int or type(t) is not int or not 0 <= c <= t or t == 0:
                raise ValueError("performance counts")
            weight += 10 * (t-c) // t
        weights[module] = weight
    ranked, seen = [], set()
    for p in catalogue["packages"]:
        ident = p["id"]
        modules = p["vocabulary_modules"]
        low, high = (p["duration_estimate_minutes"][k] for k in ("min", "max"))
        if not isinstance(ident, str) or not ident or ident in seen:
            raise ValueError("invalid package id")
        seen.add(ident)
        if not isinstance(modules, list) or not modules or any(m not in valid for m in modules):
            raise ValueError("invalid package modules")
        if type(low) is not int or type(high) is not int or not 0 < low <= high:
            raise ValueError("invalid duration")
        matched = sorted({m for m in modules if weights.get(m, 0) > 0})
        if matched:
            ranked.append(dict(id=ident, matched_modules=matched,
                               priority=max(weights[m] for m in matched),
                               reserved_minutes=high, status="inspection_only",
                               runtime_ready=False))
    ranked.sort(key=lambda p: (-p["priority"], p["id"]))
    result = []
    for p in ranked:
        if len(result) >= limit:
            break
        if p["reserved_minutes"] <= minutes:
            result.append(p)
            minutes -= p["reserved_minutes"]
    return result
