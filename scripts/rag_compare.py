"""Run the same frozen challenge against lexical, semantic and hybrid retrieval.

Requires explicit local model directory; no download or remote inference.
"""
import argparse
import json
from time import perf_counter
from rag_hybrid import E5Encoder,HybridIndex
from rag_challenge import evaluate

def compare(model_dir):
    start=perf_counter()
    idx=HybridIndex(E5Encoder(model_dir))
    initialization_ms=(perf_counter()-start)*1000
    results={}
    for method in ("bm25","semantic","hybrid"):
        results[method]=evaluate(lambda query,**kw:idx.search(query,method=method,**kw))
    return dict(model="local E5-compatible 384-d encoder",initialization_ms=initialization_ms,
                min_cosine=0.8,threshold_status="provisional, not calibrated",
                results=results)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",required=True)
    args=p.parse_args()
    print(json.dumps(compare(args.model_dir),ensure_ascii=False,indent=2))
