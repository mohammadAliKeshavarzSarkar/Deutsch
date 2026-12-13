"""Allowlisted original repository knowledge plus non-evidentiary search hints.

Only explicit fields are indexed. Prompts, solutions, learner records, textbook
pages and private material are excluded. Search hints never become evidence.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

@dataclass(frozen=True)
class Chunk:
    id: str
    document: str
    locator: str
    revision: str
    title: str
    text: str
    topic: str
    domain: str
    retrieval_text: str
    supplemental_documents: tuple = ()
    retrieval_hint_status: str = "assistant_authored_unverified"
    language: str = "de"
    access: str = "public"
    origin: str = "repository_original"
    review_status: str = "prototype"

def _normal(raw):
    return raw.replace(b"\r\n",b"\n")

def _revision(sources):
    digest=sha256()
    for path,raw in sorted(sources):
        digest.update(path.encode("utf-8"))
        digest.update(b"\0")
        digest.update(_normal(raw))
        digest.update(b"\0")
    return digest.hexdigest()

def _read(root,path):
    raw=(root/path).read_bytes()
    return raw,json.loads(raw)

def _validate_hints(data,expected):
    if not isinstance(data,dict):
        raise ValueError("retrieval hint document")
    if data.get("schema_version")!=1 or data.get("authorship")!="assistant_authored":
        raise ValueError("retrieval hint metadata")
    if data.get("review_status")!="needs_human_review":
        raise ValueError("retrieval hint review status")
    rows=data.get("topics")
    if not isinstance(rows,list):
        raise ValueError("retrieval topics")
    by_id={}
    for row in rows:
        if not isinstance(row,dict):
            raise ValueError("retrieval topic object")
        ident=row.get("id")
        if not isinstance(ident,str) or ident in by_id:
            raise ValueError("duplicate or invalid retrieval topic")
        for field in ("de","en"):
            values=row.get(field)
            if not isinstance(values,list) or not values:
                raise ValueError("retrieval phrases")
            if any(not isinstance(v,str) or not v.strip() or len(v)>180 for v in values):
                raise ValueError("invalid retrieval phrase")
            if len({v.casefold() for v in values})!=len(values):
                raise ValueError("duplicate retrieval phrase")
        by_id[ident]=row
    if set(by_id)!=set(expected):
        raise ValueError("retrieval topic coverage mismatch")
    return by_id

def load_corpus():
    root=Path(__file__).resolve().parents[1]
    result=[]
    seen=set()
    hints_path="knowledge/retrieval/topic-enrichment.json"
    hints_raw,hints_data=_read(root,hints_path)
    sources=(
        ("grammar","knowledge/grammar/taxonomy.json",("rule","example")),
        ("vocabulary","knowledge/vocabulary/modules.json",("example","practice")))
    loaded=[]
    all_topics=[]
    for domain,path,fields in sources:
        raw,rows=_read(root,path)
        prefix="G" if domain=="grammar" else "V"
        topics=[]
        for row in rows:
            topic=row.get("id")
            if not isinstance(topic,str) or len(topic)!=3 or topic[0]!=prefix or not topic[1:].isascii() or not topic[1:].isdigit():
                raise ValueError("invalid topic")
            topics.append(topic)
        loaded.append((domain,path,fields,raw,rows))
        all_topics.extend(topics)
    if len(all_topics)!=len(set(all_topics)):
        raise ValueError("duplicate source topic")
    hint_map=_validate_hints(hints_data,all_topics)
    for domain,path,fields,raw,rows in loaded:
        revision=_revision(((path,raw),(hints_path,hints_raw)))
        for row in rows:
            topic=row["id"]
            ident=domain+":"+topic
            if ident in seen: raise ValueError("duplicate chunk")
            seen.add(ident)
            values=[row["title"]]+[row[f] for f in fields]
            if not all(isinstance(v,str) and v.strip() for v in values):
                raise ValueError("empty knowledge field")
            if domain=="grammar":
                error=row.get("error")
                if not isinstance(error,str) or not error.strip():
                    raise ValueError("missing grammar error category")
                values.append("Fehlerkategorie: "+error)
            text="\n".join(values[1:])
            hint=hint_map[topic]
            retrieval_text="\n".join([topic,values[0],text]+hint["de"]+hint["en"])
            result.append(Chunk(
                ident,path,"id="+topic,revision,values[0],text,topic,domain,
                retrieval_text,(hints_path,),"assistant_authored_unverified",
                "de","public","repository_original","prototype"))
    if len(seen)!=33:
        raise ValueError("unexpected knowledge topic count")
    return tuple(result)
