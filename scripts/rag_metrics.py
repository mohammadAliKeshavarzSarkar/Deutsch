"""Topic-level retrieval metrics for corpora with multiple chunks per topic."""

def unique_topic_hits(hits,k=5):
    if type(k) is not int or not 1<=k<=20:
        raise ValueError("k")
    selected=[]
    seen=set()
    for hit in hits:
        topic=hit.get("topic")
        if not isinstance(topic,str) or not topic:
            raise ValueError("topic metadata required")
        if topic in seen:
            continue
        seen.add(topic)
        selected.append(hit)
        if len(selected)==k:
            break
    return selected

def score_topics(hits,gold_ids,k=5):
    if isinstance(gold_ids,(str,bytes)):
        raise ValueError("gold topic IDs required")
    gold=set()
    for ident in gold_ids:
        if not isinstance(ident,str) or ":" not in ident:
            raise ValueError("invalid gold ID")
        gold.add(ident.rsplit(":",1)[1])
    selected=unique_topic_hits(hits,k)
    ranked_topics=[h["topic"] for h in selected]
    if not gold:
        return dict(recall=None,rr=None,hits=selected,topics=ranked_topics)
    recall=len(gold.intersection(ranked_topics))/len(gold)
    rr=next((1/i for i,topic in enumerate(ranked_topics,1) if topic in gold),0)
    return dict(recall=recall,rr=rr,hits=selected,topics=ranked_topics)
