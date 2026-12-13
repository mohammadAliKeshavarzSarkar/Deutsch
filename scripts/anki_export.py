"""Export original or rights-cleared notes only; never export learner state."""
import csv
def export_notes(notes, stream):
    ids=set()
    stream.write("#separator:Tab\n#html:false\n#columns:ID\tFront\tBack\tTags\n#tags column:4\n")
    writer=csv.writer(stream,delimiter="\t",lineterminator="\n")
    for n in notes:
        if n["id"] in ids: raise ValueError("duplicate ID")
        if n.get("origin")!="original" and not n.get("export_rights_verified"): raise ValueError("rights")
        ids.add(n["id"])
        writer.writerow([n["id"],n["front"],n["back"],n["tags"]])
