"""Allowlisted original repository knowledge; never index textbooks or answer keys."""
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
    language: str = "de"
    access: str = "public"
    origin: str = "repository_original"
    review_status: str = "prototype"

def load_corpus():
    root=Path(__file__).resolve().parents[1]
    result=[]
    seen=set()
    # Explicit field allowlist excludes prompts and answer keys.
    for domain,path,fields in (
        ("grammar","knowledge/grammar/taxonomy.json",("rule","example")),
        ("vocabulary","knowledge/vocabulary/modules.json",("example","practice"))):
        raw=(root/path).read_bytes()
        rows=json.loads(raw)
        revision=sha256(raw.replace(b"\r\n",b"\n")).hexdigest()
        for row in rows:
            topic=row["id"]
            prefix="G" if domain=="grammar" else "V"
            if not isinstance(topic,str) or len(topic)!=3 or topic[0]!=prefix or not topic[1:].isascii() or not topic[1:].isdigit():
                raise ValueError("invalid topic")
            ident=domain+":"+topic
            if ident in seen: raise ValueError("duplicate chunk")
            seen.add(ident)
            values=[row["title"]]+[row[f] for f in fields]
            if not all(isinstance(v,str) and v.strip() for v in values):
                raise ValueError("empty knowledge field")
            result.append(Chunk(ident,path,"id="+topic,revision,values[0],
                                "\n".join(values[1:]),topic,domain))
    return tuple(result)
