"""Local deterministic BM25 retrieval over evidence plus isolated search hints."""
from collections import Counter
from dataclasses import asdict
from math import log
import re
import unicodedata
from rag_corpus import load_corpus, topic_retrieval_texts

STOP=set("der die das den dem des ein eine einer einem einen eines und oder in im am an auf zu zum zur ist sind mit für von wie was warum ich mir sich bitte erkläre erklären".split())

def tokens(text):
    if not isinstance(text,str): raise ValueError("text")
    return [t for t in re.findall(r"[^\W_]+",unicodedata.normalize("NFC",text).casefold())
            if t not in STOP]

class Index:
    def __init__(self):
        # The corpus loader has a fixed repository allowlist; hints are search-only.
        self.chunks=load_corpus()
        self.freq=[Counter(tokens(c.retrieval_text)) for c in self.chunks]
        self.lengths=[sum(f.values()) for f in self.freq]
        self.avg=sum(self.lengths)/len(self.lengths)
        self.df=Counter(t for f in self.freq for t in f)
        self.topic_texts=topic_retrieval_texts(self.chunks)
        self.topic_ids=list(self.topic_texts)
        self.topic_groups={topic:[c for c in self.chunks if c.topic==topic] for topic in self.topic_ids}
        self.topic_primary={topic:next(c for c in rows if c.source_field=="topic_record") for topic,rows in self.topic_groups.items()}
        self.topic_domains={topic:rows[0].domain for topic,rows in self.topic_groups.items()}
        self.topic_freq=[Counter(tokens(self.topic_texts[t])) for t in self.topic_ids]
        self.topic_lengths=[sum(f.values()) for f in self.topic_freq]
        self.topic_n=len(self.topic_ids)
        self.topic_avg=sum(self.topic_lengths)/self.topic_n
        self.topic_df=Counter(t for f in self.topic_freq for t in f)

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

    def search_topics(self,query,*,k=5,domain=None,topic=None):
        """Rank complete topic representations, returning one section as evidence."""
        if type(k) is not int or not 1<=k<=20: raise ValueError("k")
        if domain not in (None,"grammar","vocabulary"): raise ValueError("domain")
        if topic is not None and topic not in self.topic_groups: raise ValueError("topic")
        terms=set(tokens(query))
        if not terms: return []
        scored=[]
        for ident,f,dl in zip(self.topic_ids,self.topic_freq,self.topic_lengths):
            if domain and self.topic_domains[ident]!=domain or topic and ident!=topic:
                continue
            score=sum(log(1+(self.topic_n-self.topic_df[t]+0.5)/(self.topic_df[t]+0.5))*
                      f[t]*2.2/(f[t]+1.2*(0.25+0.75*dl/self.topic_avg))
                      for t in sorted(terms) if f[t])
            if score>0:
                scored.append((score,ident))
        if not scored: return []
        raw=self.search(query,k=20,domain=domain,topic=topic)
        best_by_topic={}
        for hit in raw:
            best_by_topic.setdefault(hit["topic"],hit)
        results=[]
        for score,ident in sorted(scored,key=lambda x:(-x[0],x[1])):
            hit=best_by_topic.get(ident)
            if hit is None:
                hit=asdict(self.topic_primary[ident])
                hit.pop("retrieval_text")
            else:
                hit=dict(hit)
            hit.update(score=score,method="bm25_topic",evidence_role="reference_data_only")
            results.append(hit)
        return results[:k]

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
