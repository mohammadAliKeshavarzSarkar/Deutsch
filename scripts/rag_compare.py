"""Run lexical, semantic and RRF comparisons on frozen retrieval challenges.

Requires explicit local model directory; no download or remote inference.
"""
import argparse
import json
from time import perf_counter
from rag_hybrid import E5Encoder,HybridIndex
from rag_challenge import evaluate as evaluate_v1
from rag_challenge_v2 import evaluate as evaluate_v2

def compare(model_dir):
    start=perf_counter()
    idx=HybridIndex(E5Encoder(model_dir))
    initialization_ms=(perf_counter()-start)*1000
    results={}
    for method in ("bm25","semantic","hybrid"):
        search=lambda query,**kw: idx.search(query,method=method,**kw)
        raw_search=lambda query,**kw: idx.search_chunks(query,method=method,**kw)
        results[method]=dict(challenge_v1=evaluate_v1(search,raw_search=raw_search),
                             challenge_v2=evaluate_v2(search,raw_search=raw_search))
    return dict(model="local multilingual-e5-small, pinned weights",
                corpus_size=len(idx.chunks),topic_count=len(idx.topics),initialization_ms=initialization_ms,
                min_cosine=0.8,threshold_status="provisional, not calibrated",
                results=results,
                evaluation_note="assistant-authored relevance judgments; not independent validation")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",required=True)
    args=p.parse_args()
    print(json.dumps(compare(args.model_dir),ensure_ascii=False,indent=2))
