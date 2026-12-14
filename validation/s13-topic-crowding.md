# S13 — Topic crowding experiment

Latest baseline: 6f61a0334e116dd5d9b1c1814f2f8d8b858647a0. The benchmark reports a mean duplicate-chunk rate around 35% in the inspected diagnostic sets. Added an evaluation-only variant that keeps the highest-scoring chunk per topic independently in lexical and dense candidate lists before the existing gated RRF ranker. It reports calibration and challenge-v2 diagnostic metrics side-by-side. This is not a production policy and is not tuned on challenge-v2. Tests verify deterministic de-duplication, metadata fail-closed behavior, topic coverage, and that live rank is unchanged. The v2 cases remain assistant-authored diagnostics; independent review and blind holdout are still absent.

## Completed experiment — 2026-12-14

PR #5 corrected head cfda6cad9cdf808139c2df0653bf9a6898e205ce: regression run 49247570083 and semantic run 49247569935 succeeded. Merged as 851827651684419638b01e5b2370efdd03ed6bda.

| Challenge-v2 policy | Recall@5 | MRR@5 | Negative abstention |
|---|---:|---:|---:|
| Baseline | .8182 | .6172 | .6667 |
| Topic balance | .8182 | .6172 | .6667 |
| Lexical corroboration | .5455 | .4303 | .8333 |

Topic balancing is a no-op on these prepared topic-level candidates; raw chunk redundancy (35.33%) is measured separately and is not evidence of duplicate topics in the ranker input. Strict corroboration loses nine positive hits while preventing two unsupported accepts. Neither variant is promoted. Baseline failures: four rank cutoffs, two missing candidates, four unsupported accepts. Next investigate candidate generation and mixed-intent diagnostics. No independent validation or production approval.
