"""Export original or rights-cleared notes only; never export learner state."""
import csv, io
def export_notes(notes, stream):
    destination=stream
    stream=io.StringIO()
    ids=set()
    stream.write("#separator:Tab\n#html:false\n#columns:ID\tFront\tBack\tTags\n#tags column:4\n")
    writer=csv.writer(stream,delimiter="\t",lineterminator="\n")
    for n in notes:
        if n["id"] in ids: raise ValueError("duplicate ID")
        if n.get("origin")!="original" and n.get("export_rights_verified") is not True: raise ValueError("rights")
        ids.add(n["id"])
        writer.writerow([n["id"],n["front"],n["back"],n["tags"]])
    destination.write(stream.getvalue())


def export_due_notes(notes, records, today, stream, limit=100):
    """Export due reviewed vocabulary notes, not private scheduling metadata.

    Note IDs must match private retention IDs. Missing notes are skipped.
    Rights checks remain atomic in export_notes.
    """
    from datetime import date
    day=date.fromisoformat(today)
    if type(limit) is not int or limit<0:
        raise ValueError("limit")
    index={}
    for note in notes:
        ident=note["id"]
        if not isinstance(ident,str) or not ident or ident in index:
            raise ValueError("invalid or duplicate note ID")
        index[ident]=note
    due={}
    for r in records:
        if r.get("kind")!="vocabulary" or r.get("reviewed") is not True:
            continue
        ident=r["id"]
        if not isinstance(ident,str) or not ident or ident in due:
            raise ValueError("invalid or duplicate retention ID")
        due[ident]=date.fromisoformat(r["due"])
    selected=sorted((i for i,d in due.items() if d<=day and i in index),
                    key=lambda i:(due[i],i))[:limit]
    export_notes([index[i] for i in selected],stream)
    return len(selected)
