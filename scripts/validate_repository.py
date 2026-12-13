"""Repository checks. Run with python scripts/validate_repository.py."""
import json, re
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
def load(p):
    return json.loads((ROOT/p).read_text(encoding="utf-8"))
def require(condition, message):
    if not condition: raise ValueError(message)
def validate():
    for p in ROOT.rglob("*.json"):
        if ".git" not in p.parts: json.loads(p.read_text(encoding="utf-8"))
    refs=0
    for p in (ROOT/"skills").glob("*/SKILL.md"):
        for ref in re.findall(r"(?:\.\./)+[\w./-]+\.(?:md|json|py)",p.read_text(encoding="utf-8")):
            target=(p.parent/ref).resolve()
            require(target.is_relative_to(ROOT) and target.is_file(),str(p)+": "+ref)
            refs+=1
    g=load("knowledge/grammar/taxonomy.json")
    v=load("knowledge/vocabulary/modules.json")
    e=load("knowledge/tutor/error-map.json")
    gm={x["id"]:x for x in g}; vs={x["id"] for x in v}
    require(len(gm)==len(g) and len(vs)==len(v),"duplicate module")
    done=set()
    def visit(i, active):
        require(i in gm and i not in active,"invalid prerequisite: "+i)
        if i in done: return
        for j in gm[i]["requires"]: visit(j,active|{i})
        done.add(i)
    for i in gm: visit(i,set())
    require({i for x in e for i in x["topics"]}==set(gm),"grammar routing coverage")
    require(all(i in vs for x in e for i in x["vocab"]),"vocabulary routing")
    catalogue=load("textbooks/chapter-mappings/grammar-catalogue.json")
    chapters=catalogue["chapters"]
    require(len(chapters)==88 and {c["chapter"] for c in chapters}==set(range(1,89)),"grammar catalogue chapter coverage")
    require(all(c["id"]==f'GA-{c["chapter"]:03d}' and c["locators"] for c in chapters),"grammar catalogue identity or locators")
    require(all(c["grammar_modules"] and len(set(c["grammar_modules"]))==len(c["grammar_modules"]) and set(c["grammar_modules"])<=set(gm) for c in chapters),"grammar catalogue module references")
    require({m for c in chapters for m in c["grammar_modules"]}==set(gm),"grammar catalogue module coverage")
    require(all(c["runtime_ready"] is False for c in chapters),"provisional catalogue must not authorize assignments")
    require(all(c[k] is False for c in chapters for k in ("page_inspected","key_inspected","edition_confirmed","authorized_access")),"provisional catalogue attestation")
    require(all(c["selection_status"]==("provisional" if c["proposed_exercises"] else "pending") for c in chapters),"grammar catalogue selection status")
    for c in chapters:
        duration=c["duration_estimate_minutes"]
        low,high=duration["min"],duration["max"]
        require(type(low) is int and type(high) is int and 0<low<=high<=60,"grammar duration estimate")
    for chapter in chapters:
        duration=chapter["duration_estimate_minutes"]
        low, high=duration["min"], duration["max"]
        require(type(low) is int and type(high) is int and 0<low<=high,"grammar catalogue duration")
    for path, records in [
        ("knowledge/lexicon/entry.schema.json",load("knowledge/lexicon/examples.json")),
        ("knowledge/retention/private-record.schema.json",[dict(id="fixture",kind="grammar",state="aktiv",stage=0,due="2026-12-17")])]:
        schema=load(path)
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema,format_checker=FormatChecker())
        for record in records: validator.validate(record)
    return dict(references=refs,grammar=len(g),vocabulary=len(v),schemas=2)
if __name__=="__main__": print(validate())
