# S13 — Actual semantic results and gated ranking calibration

Date: 2026-12-13. Starting main: c61d7f0.

Actual model comparison: [run 49145378893](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49145378893), job 151179707699, completed successfully. Offline E5 inference on 33 public prototype chunks, challenge-v1 (14 positive, 4 unsupported queries), cosine threshold 0.8.

| Method | Recall@5 | MRR@5 | Negative abstention | Mean query ms |
| --- | ---: | ---: | ---: | ---: |
| BM25 | 0.214286 | 0.160714 | 0.75 | 0.08125 |
| Semantic | 0.571429 | 0.464286 | 0.25 | 17.36679 |
| RRF hybrid | 0.50 | 0.404762 | 0.25 | 17.94170 |

Initialization 4942.40 ms. Hybrid underperformed semantic alone. Both semantic methods returned candidates for three of four unsupported questions. These are retrieval metrics, not answer correctness.

## Changes
- 560c0f6: semantic acceptance gate, score band, weighted lexical reranking of semantic candidates only.
- 3d6c5c0: 12 calibration and 12 separate transfer cases; grid selection requiring calibration abstention >= 0.75 and recall >= 0.5. Original 18-query challenge unchanged.
- 932a310: seven tests for gates, rank, malformed evidence, separation and selection.
- 62ace5a: offline actual-model calibration step in semantic CI.
- f8948b3: roadmap update.
Readbacks verified.

[Regression run 49145628655](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49145628655), tested revision 932a310a98f3f341d13175c810b41099ec43b7f7: Ubuntu job 151180501257 passed 126/126 in 0.249s; Windows job 151180500945 passed 126/126 in 0.387s; both validators 86 references, 18 grammar, 15 vocabulary, 2 schemas, 42 vocabulary packages.

[Actual-model calibration run 49145643236](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49145643236) was in progress at last inspection. No calibrated result claimed. The small assistant-authored sets are not independent benchmarks. Score gates do not establish factual entailment. No default Brain routing change, no corpus expansion yet. Next inspect calibration logs, evaluate whether policy meets floors on transfer, improve corpus breadth and review source correctness, then integrate only supported retrieval options. Keep private learner records out of Git. No MAK, material or automation changes.
