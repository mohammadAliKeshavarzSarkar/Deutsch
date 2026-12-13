"""Advisory textbook retrieval. Never authorizes or grades textbook work."""
from collections import Counter

def recommend(catalogue, evidence, minutes, limit=3):
    """Rank provisional chapter references using reviewed topic evidence.

    Budget uses the upper duration estimate, or 60 minutes if absent.
    No learner records are written. Results are inspection suggestions only.
    """
    if type(minutes) is not int or minutes < 0 or type(limit) is not int or limit < 0:
        raise ValueError("budget or limit")
    chapters = catalogue["chapters"]
    modules = {m for c in chapters for m in c["grammar_modules"]}
    weights = Counter()
    for topic, record in evidence.items():
        if topic not in modules:
            raise ValueError("unknown topic")
        if record.get("reviewed") is not True:
            continue
        for key in ("recurring_errors", "overdue"):
            value = record.get(key, 0)
            if type(value) is not int or value < 0:
                raise ValueError(key)
            weights[topic] += min(value, 5)
        if "correct" in record or "total" in record:
            c, t = record.get("correct"), record.get("total")
            if type(c) is not int or type(t) is not int or not 0 <= c <= t or t == 0:
                raise ValueError("performance counts")
            weights[topic] += 10 * (t-c) // t
    ranked = []
    for chapter in chapters:
        if not chapter.get("proposed_exercises"):
            continue
        matched = sorted(m for m in set(chapter["grammar_modules"]) if weights[m] > 0)
        if not matched:
            continue
        duration = chapter.get("duration_minutes", {"min":60,"max":60})
        low, high = duration.get("min"), duration.get("max")
        if type(low) is not int or type(high) is not int or not 0 < low <= high:
            raise ValueError("invalid duration")
        duration = chapter.get("duration_estimate_minutes", {"min":60,"max":60})
        low, high = duration["min"], duration["max"]
        if type(low) is not int or type(high) is not int or not 0 < low <= high:
            raise ValueError("duration estimate")
        ranked.append(dict(id=chapter["id"], chapter=chapter["chapter"],
                           matched_modules=matched, priority=max(weights[m] for m in matched),
                           reserved_minutes=high, status="inspection_only",
                           runtime_ready=False))
    ranked.sort(key=lambda x: (-x["priority"], x["chapter"]))
    selected = []
    for candidate in ranked:
        if len(selected) >= limit:
            break
        if candidate["reserved_minutes"] <= minutes:
            selected.append(candidate)
            minutes -= candidate["reserved_minutes"]
    return selected
