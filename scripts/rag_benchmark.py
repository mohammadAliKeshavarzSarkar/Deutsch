"""Small hand-labelled development benchmark, not an independent test set."""
import json
from rag_search import Index
from rag_metrics import score_topics

# Judgments inspected against the current titles/rules/examples. Relevant IDs
# are deliberately conservative; related but different concepts may also help.
QUERIES=[
    ("Adjektivdeklination nach Artikeltyp",("grammar:G02",)),
    ("Verbzweitstellung Satzklammer",("grammar:G07",)),
    ("Indirekte Rede Irrealität",("grammar:G11",)),
    ("Nominalgruppen ohne Sinnverlust",("grammar:G12",)),
    ("Partizipialattribute Flexion",("grammar:G13",)),
    ("um zu Subjektbezug",("grammar:G14",)),
    ("Textkohärenz Referenzen Übergänge",("grammar:G17",)),
    ("wissenschaftlicher Sprachstil Präzision",("grammar:G16",)),
    ("Verben mit Präpositionen",("grammar:G04","vocabulary:V04")),
    ("eine Entscheidung treffen",("vocabulary:V05",)),
    ("Synonyme Antonyme",("vocabulary:V07",)),
    ("Termin vereinbaren",("vocabulary:V11",)),
    ("Aufgabenstellung",("vocabulary:V13",)),
    ("Wortbildung Auswertung",("vocabulary:V08",)),
]

def evaluate(k=5):
    idx=Index()
    known={c.id for c in idx.chunks}
    recalls=[]
    ranks=[]
    results=[]
    for query,relevant in QUERIES:
        gold=set(relevant)
        if not gold or not gold<=known: raise ValueError("invalid judgments")
        candidates=idx.search(query,k=min(20,k*3))
        scored=score_topics(candidates,relevant,k=k)
        ids=[h["id"] for h in scored["hits"]]
        recalls.append(scored["recall"])
        ranks.append(scored["rr"])
        results.append(dict(query=query,relevant=list(relevant),retrieved=ids,
                            retrieved_topics=scored["topics"],recall=scored["recall"],rr=scored["rr"]))
    return dict(method="bm25",k=k,corpus_size=len(idx.chunks),queries=len(QUERIES),
                recall=sum(recalls)/len(recalls),mrr=sum(ranks)/len(ranks),
                cases=results,scope="hand-labelled development set")

if __name__=="__main__":
    print(json.dumps(evaluate(),ensure_ascii=False,indent=2))
