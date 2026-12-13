"""Convert reviewed, due private records into advisory curriculum evidence."""
from datetime import date
from collections import Counter

def due_evidence(records, today, grammar_modules, vocabulary_modules):
    day = date.fromisoformat(today)
    groups = {"grammar": set(grammar_modules), "vocabulary": set(vocabulary_modules)}
    counts = {k: Counter() for k in groups}
    seen = set()
    for r in records:
        if r.get("reviewed") is not True:
            continue
        ident, kind, module = r["id"], r["kind"], r["module"]
        if not isinstance(ident, str) or not ident or ident in seen:
            raise ValueError("invalid or duplicate review id")
        seen.add(ident)
        if kind not in groups or module not in groups[kind]:
            raise ValueError("unknown review module")
        if date.fromisoformat(r["due"]) <= day:
            counts[kind][module] += 1
    return {
        "skill_evidence": {k: {"reviewed": True, "overdue": sum(c.values())}
                           for k,c in counts.items() if c},
        "grammar_evidence": {m: {"reviewed": True, "overdue": n}
                             for m,n in counts["grammar"].items()},
        "vocabulary_evidence": {m: {"reviewed": True, "overdue": n}
                                for m,n in counts["vocabulary"].items()},
    }

def retention_plan(minutes, records, today, grammar_catalogue, vocabulary_catalogue, limit=3):
    from curriculum import combined_textbook_plan
    from pathlib import Path
    import json
    root = Path(__file__).resolve().parents[1]
    vocabulary = json.loads((root/"knowledge/vocabulary/modules.json").read_text(encoding="utf-8"))
    g = {m for c in grammar_catalogue["chapters"] for m in c["grammar_modules"]}
    v = {m["id"] for m in vocabulary}
    e = due_evidence(records, today, g, v)
    return combined_textbook_plan(minutes, e["skill_evidence"], e["grammar_evidence"],
                                  e["vocabulary_evidence"], grammar_catalogue,
                                  vocabulary_catalogue, limit)
