"""Session-local activation from independently reviewed textbook metadata."""
from tutor import assignment_valid, textbook_score_ready

def activate(catalogue, chapter_id, review):
    """Return an assignment only after explicit review; never mutate the catalogue."""
    matches = [c for c in catalogue["chapters"] if c["id"] == chapter_id]
    if len(matches) != 1 or not matches[0].get("proposed_exercises"):
        raise ValueError("unknown or unselected chapter")
    if review.get("reviewed") is not True or review.get("chapter_id") != chapter_id:
        raise ValueError("chapter review required")
    if review.get("exercise") != matches[0]["proposed_exercises"]:
        raise ValueError("review must match proposed selection")
    assignment = {k: review.get(k) for k in (
        "objective","prompt","isbn","edition","page","exercise","evidence",
        "page_inspected","edition_confirmed","authorized_access",
        "key_status","key_inspected","key_locator")}
    assignment.update(id=chapter_id, origin="textbook")
    if not assignment_valid(assignment):
        raise ValueError("assignment verification incomplete")
    if assignment["key_status"] != "unavailable" and not textbook_score_ready(assignment):
        raise ValueError("key verification incomplete")
    return assignment
