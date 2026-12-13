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
