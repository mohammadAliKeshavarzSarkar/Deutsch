"""Conservative calibrated retrieval policy, not semantic entailment."""
from dataclasses import dataclass
from math import isfinite
from rag_search import citation_gate

@dataclass(frozen=True)
class Policy:
    accept: float
    band: float
    lexical_weight: float

    def __post_init__(self):
        if not all(type(v) in (int,float) and isfinite(v) for v in (self.accept,self.band,self.lexical_weight)):
            raise ValueError("invalid policy")
        if not 0<=self.accept<=1 or not 0<=self.band<=2 or not 0<=self.lexical_weight<=1:
            raise ValueError("policy bounds")

def rank(lexical,dense,policy,*,k=5):
    """Require semantic acceptance before lexical reranking; never add lexical-only hits."""
    if type(k) is not int or not 1<=k<=20: raise ValueError("k")
    for hits in (lexical,dense):
        ids=[h["id"] for h in hits]
        if len(set(ids))!=len(ids) or (ids and not citation_gate(hits,ids)):
            raise ValueError("invalid evidence ranking")
    if any(type(h.get("score")) not in (int,float) or not isfinite(h["score"]) or not -1.001<=h["score"]<=1.001 for h in dense):
        raise ValueError("cosine score")
    dense=sorted(dense,key=lambda h:(-h["score"],h["id"]))
    if not dense or dense[0]["score"]<policy.accept:
        return []
    top=dense[0]["score"]
    # Apply the absolute acceptance threshold to every candidate; the relative
    # band is an additional narrowing rule, never a substitute for it.
    eligible=[h for h in dense if h["score"]>=policy.accept
              and h["score"]>=top-policy.band]
    lexrank={h["topic"]:i for i,h in enumerate(lexical,1)}
    ranked=[]
    for i,h in enumerate(eligible,1):
        lr=lexrank.get(h["topic"])
        score=1/(60+i)+(policy.lexical_weight/(60+lr) if lr else 0)
        ranked.append(dict(h,score=score,cosine=h["score"],method="gated_hybrid"))
    return sorted(ranked,key=lambda h:(-h["score"],-h["cosine"],h["id"]))[:k]

def search(index,query,policy,*,k=5,domain=None,topic=None):
    lexical=index.search(query,k=20,domain=domain,topic=topic,method="bm25")
    dense=index.search(query,k=20,domain=domain,topic=topic,method="semantic",min_cosine=-1)
    return rank(lexical,dense,policy,k=k)
