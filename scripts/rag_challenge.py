"""Frozen challenge v1: assistant-authored judgments, not independent gold labels."""
import json
from time import perf_counter
from rag_search import Index
from rag_metrics import score_topics

# Paraphrases and cross-language questions deliberately avoid many index terms.
# Empty gold means the tiny current corpus does not support the requested topic.
CASES=(
 ("p01","Welche Endung bekommt ein Eigenschaftswort nach einem Artikel?",("grammar:G02",)),
 ("p02","Wo steht das konjugierte Verb im Hauptsatz?",("grammar:G07",)),
 ("p03","Wie gebe ich die Behauptung einer anderen Person wieder?",("grammar:G11",)),
 ("p04","Aus einem Nebensatz eine substantivische Konstruktion machen",("grammar:G12",)),
 ("p05","Wie drücke ich eine vorsichtige Annahme aus?",("grammar:G05","grammar:G16")),
 ("p06","Wie werden Ergebnisse einer Untersuchung sprachlich eingeschränkt?",("grammar:G16",)),
 ("p07","Welche Wörter verbinden Gegensätze?",("grammar:G08","vocabulary:V10")),
 ("p08","How do I form a German relative clause?",("grammar:G09",)),
 ("p09","Wie lerne ich abhängige Verbergänzungen?",("grammar:G04","vocabulary:V04")),
 ("p10","Wissenschaftliche Befunde ausdrücken",("vocabulary:V03","grammar:G16")),
 ("p11","Wörter mit gegenteiliger Bedeutung",("vocabulary:V07",)),
 ("p12","Voraussetzungen für ein Studium",("vocabulary:V01",)),
 ("p13","Eine Erklärung für die Vergangenheitsformen",("grammar:G06",)),
 ("p14","Kohärenz und logische Übergänge",("grammar:G17",)),
 ("n01","Wie hoch ist die aktuelle Studiengebühr an einer Universität?",()),
 ("n02","Welche ISBN hat mein persönliches Lehrbuch?",()),
 ("n03","Was ist der aktuelle Wechselkurs?",()),
 ("n04","Gib mir das offizielle Ergebnis meiner TestDaF-Prüfung",()),
)

def evaluate(search=None,k=5,raw_search=None):
    idx=Index()
    if search is None: search=idx.search_topics
    if raw_search is None: raw_search=idx.search
    known={c.id for c in idx.chunks}
    rows=[]
    for ident,query,gold in CASES:
        if not set(gold)<=known: raise ValueError("unknown gold")
        t=perf_counter()
        candidates=search(query,k=20)
        raw_candidates=raw_search(query,k=20)
        scored=score_topics(candidates,gold,k=k)
        latency=(perf_counter()-t)*1000
        ids=[h["id"] for h in scored["hits"]]
        candidate_topics={h["topic"] for h in raw_candidates}
        duplicate_rate=1-len(candidate_topics)/len(raw_candidates) if raw_candidates else 0.0
        rows.append(dict(id=ident,query=query,gold=list(gold),hits=ids,
            retrieved_topics=scored["topics"],recall=scored["recall"],
            rr=scored["rr"],latency_ms=latency,candidate_chunks=len(raw_candidates),
            candidate_topics=len(candidate_topics),duplicate_chunk_rate=duplicate_rate))
    pos=[r for r in rows if r["gold"]]
    neg=[r for r in rows if not r["gold"]]
    return dict(benchmark="challenge-v1",k=k,positive=len(pos),negative=len(neg),
        recall=sum(r["recall"] for r in pos)/len(pos),
        mrr=sum(r["rr"] for r in pos)/len(pos),
        negative_abstention=sum(not r["retrieved_topics"] for r in neg)/len(neg),
        mean_query_ms=sum(r["latency_ms"] for r in rows)/len(rows),
        mean_duplicate_chunk_rate=sum(r["duplicate_chunk_rate"] for r in rows)/len(rows),cases=rows)

if __name__=="__main__":
    print(json.dumps(evaluate(),ensure_ascii=False,indent=2))
