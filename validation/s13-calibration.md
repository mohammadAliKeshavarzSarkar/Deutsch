# S13 — Retrieval corpus, evaluation and calibration status

Date: 2026-12-14. Current main revision at this checkpoint: `45cc1ff68ff9a40ad354e61ccf92a7c98c4f10be`.

## Corpus and provenance

- 18 base grammar topics and 15 base vocabulary topics (33 learning topics).
- 12 assistant-authored grammar concept cards, divided into indexed sections.
- 81 retrieval chunks across 45 parent documents and 33 topics.
- German/English retrieval hints for the 33 topics; hints are search-only and are not evidence.
- The allowlisted loader excludes exercise prompts, solutions, learner records, private data and textbook passages.
- Each chunk records exact source fields, immutable source revision metadata and conservative rights fields. Repository visibility does not grant a third-party license or redistribution rights.
- The 12 concept cards and retrieval hints remain assistant-authored and require human review. IDS grammis references have not been independently audited claim by claim.
- Source identity and revision validation do not prove semantic entailment, factual correctness or pedagogical quality.

## Retrieval evaluation — actual offline CI

The benchmark uses a pinned local multilingual-E5-small model for CPU inference. No hosted inference API is used. Challenge-v2 contains 33 positive and 12 unsupported queries; all 33 topics are represented. All judgments are assistant-authored, not independent gold labels.

| Method | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| BM25 | 0.4848 | 0.3965 | 0.5833 |
| Semantic E5 | 0.8182 | 0.6172 | 0.6667 |
| RRF hybrid | 0.7273 | 0.5000 | 0.4167 |

Semantic retrieval is the strongest of these three on this development challenge, but one third of the unsupported queries still receive results. RRF underperforms semantic-only here. This does not justify enabling semantic retrieval as the Brain default.

## Gated policy calibration

The current policy was selected from a 36-case assistant-authored calibration set (24 positive and 12 unsupported queries).

Selected parameters:
- semantic acceptance floor: `0.80`
- relative score band: `0.60`
- lexical reranking weight: `0.0`

| Set | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| Calibration (36 cases) | 0.8750 | 0.7389 | 0.8333 |
| Challenge-v2 (45 cases) | 0.8182 | 0.6172 | 0.6667 |

The wide relative band and zero lexical weight show that the calibration procedure currently chooses a policy dominated by the absolute cosine threshold; lexical evidence does not corroborate the selected results. The calibration score is not a generalization result. The challenge-v2 set has been inspected during development and is diagnostic, not a blind holdout.

The policy gate explicitly reports:
- `calibration_passed=true`
- `generalization_passed=false`
- `generalization_status=not_independently_validated`
- `production_ready=false`
- `brain_default_enabled=false`

## CI evidence

- PR #2: https://github.com/mohammadAliKeshavarzSarkar/Deutsch/pull/2 — merged as `45cc1ff68ff9a40ad354e61ccf92a7c98c4f10be`.
- Regression on final PR head [49240838920](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49240838920): Windows and Ubuntu passed, 175 tests each; repository validators passed.
- Offline semantic benchmark on final PR head [49240838906](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49240838906): passed, including local model provisioning, token/chunk audit, retrieval comparison and calibration diagnostics.
- Post-merge main regression [49241154278](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49241154278): passed.
- Post-merge main semantic benchmark [49241154303](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49241154303): recorded as running at the time this document was prepared; the passing PR-head run above is the available completed evidence.

## Remaining S13 acceptance gates

1. Inspect per-query semantic confidence, score margin and lexical corroboration, especially false accepts among unsupported queries.
2. Build an independently authored, blind evaluation set with qualified German-language judgments. Assistant-authored calibration/challenge cases cannot establish independent generalization.
3. Review each concept-card claim against its cited IDS grammis source; exact-host validation is not claim-level citation entailment.
4. Evaluate citation entailment separately from source identity and retrieval relevance.
5. Test out-of-domain, ambiguous, malformed, adversarial and mixed-intent requests; do not rely on one cosine threshold as a universal OOD detector.
6. Verify Brain integration gates and prove lexical remains default until the independent validation criteria are met.

MAK remained read-only. No private learner records, textbook passages, MAK files or existing automations were modified. S14–S18 remain inactive until S13 is closed and the user explicitly authorizes proceeding.
