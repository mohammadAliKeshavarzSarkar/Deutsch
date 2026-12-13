"""Allowlisted original repository knowledge plus review-gated search and concept data.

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
    source_refs: tuple = ()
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

def _validate_cards(data,grammar_topics):
    if not isinstance(data,dict) or data.get("schema_version")!=1:
        raise ValueError("concept card document")
    if data.get("authorship")!="assistant_authored" or data.get("review_status")!="needs_human_review":
        raise ValueError("concept card review metadata")
    cards=data.get("cards")
    if not isinstance(cards,list):
        raise ValueError("concept cards")
    result={}
    for card in cards:
        if not isinstance(card,dict):
            raise ValueError("concept card object")
        ident=card.get("id")
        topic=card.get("topic")
        if (not isinstance(ident,str) or ident in result or
            not isinstance(topic,str) or topic not in grammar_topics or
            ident!="grammar:concept:"+topic):
            raise ValueError("concept card identity")
        for field in ("title","explanation","distinction"):
            if not isinstance(card.get(field),str) or not card[field].strip():
                raise ValueError("concept card text")
        for field in ("examples","common_errors","source_refs"):
            values=card.get(field)
            if not isinstance(values,list) or not values:
                raise ValueError("concept card supporting fields")
            if any(not isinstance(v,str) or not v.strip() for v in values):
                raise ValueError("concept card supporting text")
        if len(card["examples"])<2 or len(card["common_errors"])<1:
            raise ValueError("concept card pedagogical depth")
        if any(not u.startswith("https://grammis.ids-mannheim.de/") for u in card["source_refs"]):
            raise ValueError("concept card source allowlist")
        if any(k in card for k in ("prompt","answer","solution","answer_key")):
            raise ValueError("exercise material is not indexable")
        result[ident]=card
    if len(result)!=len({c["topic"] for c in cards}):
        raise ValueError("duplicate concept topic")
    return result

def load_corpus():
    root=Path(__file__).resolve().parents[1]
    result=[]
    seen=set()
    hints_path="knowledge/retrieval/topic-enrichment.json"
    cards_path="knowledge/grammar/concept-cards.json"
    hints_raw,hints_data=_read(root,hints_path)
    cards_raw,cards_data=_read(root,cards_path)
    sources=(
        ("grammar","knowledge/grammar/taxonomy.json",("rule","example")),
        ("vocabulary","knowledge/vocabulary/modules.json",("example","practice")))
    loaded=[]
    all_topics=[]
    grammar_topics=set()
    for domain,path,fields in sources:
        raw,rows=_read(root,path)
        prefix="G" if domain=="grammar" else "V"
        topics=[]
        for row in rows:
            topic=row.get("id")
            if not isinstance(topic,str) or len(topic)!=3 or topic[0]!=prefix or not topic[1:].isascii() or not topic[1:].isdigit():
                raise ValueError("invalid topic")
            topics.append(topic)
        if domain=="grammar":
            grammar_topics=set(topics)
        loaded.append((domain,path,fields,raw,rows))
        all_topics.extend(topics)
    if len(all_topics)!=len(set(all_topics)):
        raise ValueError("duplicate source topic")
    hint_map=_validate_hints(hints_data,all_topics)
    cards=_validate_cards(cards_data,grammar_topics)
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
                id=ident,document=path,locator="id="+topic,revision=revision,
                title=values[0],text=text,topic=topic,domain=domain,
                retrieval_text=retrieval_text,supplemental_documents=(hints_path,),
                source_refs=(),retrieval_hint_status="assistant_authored_unverified",
                language="de",access="public",origin="repository_original",review_status="prototype"))
    grammar_raw=next(raw for domain,path,fields,raw,rows in loaded if domain=="grammar")
    for ident,card in cards.items():
        topic=card["topic"]
        text="\n".join([
            card["explanation"],"Unterscheidung: "+card["distinction"],
            "Beispiele: "+" ".join(card["examples"]),
            "Typische Fehler: "+" ".join(card["common_errors"])])
        hint=hint_map[topic]
        retrieval_text="\n".join([topic,card["title"],text]+hint["de"]+hint["en"])
        revision=_revision(((cards_path,cards_raw),(hints_path,hints_raw),
                            ("knowledge/grammar/taxonomy.json",grammar_raw)))
        if ident in seen: raise ValueError("duplicate chunk")
        seen.add(ident)
        result.append(Chunk(
            id=ident,document=cards_path,locator="id="+ident,revision=revision,
            title=card["title"],text=text,topic=topic,domain="grammar",
            retrieval_text=retrieval_text,
            supplemental_documents=(hints_path,"knowledge/grammar/taxonomy.json"),
            source_refs=tuple(card["source_refs"]),
            retrieval_hint_status="assistant_authored_unverified",
            language="de",access="public",origin="assistant_authored",
            review_status="needs_human_review"))
    if len(seen)!=len(all_topics)+len(cards):
        raise ValueError("unexpected knowledge chunk count")
    return tuple(result)
