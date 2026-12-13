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
    for path, records in [
        ("knowledge/lexicon/entry.schema.json",load("knowledge/lexicon/examples.json")),
        ("knowledge/retention/private-record.schema.json",[dict(id="fixture",kind="grammar",state="aktiv",stage=0,due="2026-12-17")])]:
        schema=load(path)
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema,format_checker=FormatChecker())
        for record in records: validator.validate(record)
    return dict(references=refs,grammar=len(g),vocabulary=len(v),schemas=2)
if __name__=="__main__": print(validate())
