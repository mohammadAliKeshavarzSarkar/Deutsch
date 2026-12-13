"""Optional offline E5 semantic retrieval and reciprocal rank fusion.

Requires locally provisioned trusted multilingual-e5-small weights. Never
downloads a model, sends text to a service, or silently substitutes lexical search.
"""
from pathlib import Path
from dataclasses import asdict
from math import isfinite
from rag_search import Index,tokens,citation_gate

class E5Encoder:
    def __init__(self,model_dir):
        path=Path(model_dir)
        if not path.is_dir(): raise FileNotFoundError("local E5 model directory required")
        import torch
        from transformers import AutoModel,AutoTokenizer
        self.torch=torch
        self.tokenizer=AutoTokenizer.from_pretrained(str(path.resolve()),local_files_only=True,trust_remote_code=False)
        self.model=AutoModel.from_pretrained(str(path.resolve()),local_files_only=True,trust_remote_code=False,use_safetensors=True).to("cpu").eval()
        if self.model.config.hidden_size!=384: raise ValueError("expected 384-dimensional E5-small model")

    def encode(self,texts):
        torch=self.torch
        with torch.inference_mode():
            batch=self.tokenizer(texts,max_length=512,padding=True,truncation=True,return_tensors="pt")
            hidden=self.model(**batch).last_hidden_state
            mask=batch["attention_mask"].unsqueeze(-1)
            pooled=(hidden*mask).sum(dim=1)/mask.sum(dim=1).clamp(min=1)
            return torch.nn.functional.normalize(pooled,p=2,dim=1).tolist()

def _vectors(rows,n):
    if len(rows)!=n: raise ValueError("embedding count")
    for row in rows:
        if len(row)!=384 or not all(isfinite(x) for x in row) or abs(sum(x*x for x in row)-1)>0.001:
            raise ValueError("invalid normalized vector")
    return rows

class HybridIndex:
    def __init__(self,encoder):
        self.encoder=encoder
        self.lexical=Index()
        self.chunks=self.lexical.chunks
        self.vectors=_vectors(encoder.encode(["passage: "+c.retrieval_text for c in self.chunks]),len(self.chunks))

    def search(self,query,*,k=5,domain=None,topic=None,method="hybrid",min_cosine=0.8):
        if method not in ("bm25","semantic","hybrid"): raise ValueError("method")
        if type(min_cosine) not in (int,float) or not isfinite(min_cosine) or not -1<=min_cosine<=1:
            raise ValueError("cosine threshold")
        lexical=self.lexical.search(query,k=20,domain=domain,topic=topic)
        if type(k) is not int or not 1<=k<=20: raise ValueError("k")
        if method=="bm25": return lexical[:k]
        if not tokens(query): return []
        q=_vectors(self.encoder.encode(["query: "+query]),1)[0]
        dense=[]
        for c,v in zip(self.chunks,self.vectors):
            if (domain and c.domain!=domain) or (topic and c.topic!=topic): continue
            cosine=sum(a*b for a,b in zip(q,v))
            if cosine>=min_cosine:
                h=asdict(c)
                h.pop("retrieval_text")
                h.update(score=cosine,method="semantic",evidence_role="reference_data_only")
                dense.append(h)
        dense.sort(key=lambda h:(-h["score"],h["id"]))
        if method=="semantic": return dense[:k]
        return fuse(lexical,dense[:20],k=k)

def fuse(lexical,semantic,*,k=5):
    """RRF over two provenance-checked ranked lists; no score-scale mixing."""
    if type(k) is not int or not 1<=k<=20: raise ValueError("k")
    hits={}
    scores={}
    for ranking in (lexical,semantic):
        ids=[h["id"] for h in ranking]
        if len(ids)!=len(set(ids)): raise ValueError("duplicate ranked id")
        if ids and not citation_gate(ranking,ids): raise ValueError("invalid ranking")
        for rank,h in enumerate(ranking,1):
            ident=h["id"]
            hits[ident]=dict(h)
            scores[ident]=scores.get(ident,0)+1/(60+rank)
    return [dict(hits[i],method="hybrid_rrf",score=scores[i])
            for i in sorted(scores,key=lambda i:(-scores[i],i))[:k]]
