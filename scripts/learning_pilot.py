"""Reproducible synthetic learning pilot. No learner data or licensed text."""
import io
import json
from pathlib import Path
from retention import review
from retention_bridge import integrated_plan
from anki_export import export_due_notes
from tutor import assignment_valid

def run():
    root=Path(__file__).resolve().parents[1]/"textbooks/chapter-mappings"
    g=json.loads((root/"grammar-catalogue.json").read_text(encoding="utf-8"))
    v=json.loads((root/"vocabulary-catalogue.json").read_text(encoding="utf-8"))
    assignment=dict(id="pilot-original",objective="V03",origin="original",
                    prompt="Formulieren Sie einen eigenen Satz mit Erkenntnis.")
    if not assignment_valid(assignment):
        raise ValueError("invalid original assignment")
    # Synthetic reviewed outcome, not an actual learner response.
    r=review(dict(id="pilot-word",kind="vocabulary",module="V03",reviewed=True),
             "again","2026-12-16")
    evidence={"V03":{"reviewed":True,"correct":0,"total":1}}
    def plan(record):
        return integrated_plan(480,[record],"2026-12-17",g,v,{}, {},evidence)
    before=plan(r)
    stream=io.StringIO()
    exported=export_due_notes([dict(id="pilot-word",front="die Erkenntnis",
        back="insight; finding",tags="V03",origin="original")],
        [r],"2026-12-17",stream)
    after_record=review(r,"good","2026-12-17")
    after=plan(after_record)
    return dict(synthetic=True,original_assignment_valid=True,
                due_before=r["due"],due_after=after_record["due"],
                state_after=after_record["state"],exported_notes=exported,
                before=before,after=after)

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
