"""Local deterministic BM25 retrieval over evidence plus isolated search hints."""
from collections import Counter
from dataclasses import asdict
from math import log
import re
import unicodedata
from rag_corpus import load_corpus

STOP=set("der die das den dem des ein eine einer einem einen eines und oder in im am an auf zu zum zur ist sind mit für von wie was warum ich mir sich bitte erkläre erklären".split())

def tokens(text):
    if not isinstance(text,str): raise ValueError("text")
    return [t for t in re.findall(r"[^\\W_]+",unicodedata.normalize("NFC",text).casefold())
            if t not in STOP]

class Index:
    def __init__(self):
        # The corpus loader has a fixed repository allowlist; hints are search-only.
        self.chunks=load_corpus()
        self.freq=[Counter(tokens(c.retrieval_text)) for c in self.chunks]
        self.lengths=[sum(f.values()) for f in self.freq]
        self.avg=sum(self.lengths)/len(self.lengths)
        self.df=Counter(t for f in self.freq for t in f)

    def search(self,query,*,k=5,domain=None,topic=None):
        if type(k) is not int or not 1<=k<=20: raise ValueError("k")
        if domain not in (None,"grammar","vocabulary"): raise ValueError("domain")
        if topic is not None and topic not in {c.topic for c in self.chunks}: raise ValueError("topic")
        terms=set(tokens(query))
        if not terms: return []
        hits=[]
        n=len(self.chunks)
        for c,f,dl in zip(self.chunks,self.freq,self.lengths):
            if domain and c.domain!=domain or topic and c.topic!=topic: continue
            score=sum(log(1+(n-self.df[t]+0.5)/(self.df[t]+0.5))*
                      f[t]*2.2/(f[t]+1.2*(0.25+0.75*dl/self.avg))
                      for t in sorted(terms) if f[t])
            if score>0:
                hit=asdict(c)
                # Search aliases never enter the evidence payload sent to a tutor.
                hit.pop("retrieval_text")
                hit.update(score=score,method="bm25",evidence_role="reference_data_only")
                hits.append(hit)
        return sorted(hits,key=lambda h:(-h["score"],h["id"]))[:k]

def citation_gate(hits,cited_ids):
    """Verify exact repository evidence identity; not semantic entailment."""
    original={c.id:asdict(c) for c in load_corpus()}
    dynamic={"score","method","evidence_role","cosine"}
    for h in hits:
        if not isinstance(h,dict):
            raise ValueError("evidence object required")
        ident=h.get("id")
        if ident not in original:
            raise ValueError("unrecognized evidence")
        expected=original[ident]
        allowed=(set(expected)-{"retrieval_text"})|dynamic
        if set(h)-allowed:
            raise ValueError("unrecognized evidence metadata")
        if any(h.get(k)!=v for k,v in expected.items() if k!="retrieval_text"):
            raise ValueError("unrecognized or altered evidence")
        if h.get("evidence_role")!="reference_data_only":
            raise ValueError("evidence role")
    if isinstance(cited_ids,(str,bytes)):
        raise ValueError("citation list required")
    ids=list(cited_ids)
    available={h["id"] for h in hits}
    return bool(ids) and all(isinstance(i,str) and i in available for i in ids)
