# S13 — Retrieval corpus, topic-level benchmark and calibration checkpoint

Date: 2026-12-13. Current main checkpoint: `be3a2ec804ec45a421f75601ace2f69e22d07224`.

## Current corpus

- 18 base grammar topics and 15 base vocabulary topics.
- 12 assistant-authored grammar concept cards, linked to references in the IDS grammis domain.
- 45 retrieval chunks covering 33 unique learning topics.
- German/English search aliases for all 33 topics.
- All concept cards and search aliases remain marked for human review; references have not been independently audited claim by claim.
- The allowlisted loader excludes exercise prompts, solutions, learner records, private data and textbook passages.
- Search-only aliases are used to improve BM25 and E5 candidate discovery. They are removed from returned evidence; the tutor receives source text, stable ID, locator, revision and review metadata.
- Source identity and revision checks do not prove semantic entailment or factual correctness.

## Topic-level measurement correction

The corpus now contains more than one evidence chunk for some grammar topics. Earlier challenge scores counted chunk IDs, allowing a base module and its concept card to consume two positions in a top-five ranking. This overstated or understated topic coverage depending on the query.

The current evaluators now:
1. retrieve a wider candidate window;
2. preserve the highest-ranked evidence chunk for each unique topic;
3. score Recall@5 and MRR@5 over distinct topics;
4. measure negative abstention using the unique-topic result.

This is the appropriate metric for the current 33-topic coverage challenge. It is not a measure of answer correctness.

## Actual offline model comparison

Workflow: [Offline semantic retrieval benchmark run 49149678061](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49149678061), job 151193453063. The pinned multilingual-E5-small model was provisioned for local CPU inference. No hosted inference API was used.

### Challenge-v1 — 14 positive, 4 unsupported queries

| Method | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| BM25 | 0.6071 | 0.5595 | 0.5000 |
| Semantic E5 | 0.7857 | 0.7143 | 0.5000 |
| RRF hybrid | 0.7857 | 0.7202 | 0.5000 |

### Challenge-v2 — 33 positive, 12 unsupported queries; all 33 topics covered

| Method | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| BM25 | 0.4848 | 0.3914 | 0.5833 |
| Semantic E5 | 0.8182 | 0.6071 | 0.8333 |
| RRF hybrid | 0.7273 | 0.5035 | 0.5833 |

Mean per-query latency on this CPU CI runner for challenge-v2 was approximately 0.19 ms for BM25, 18.23 ms for semantic E5, and 21.69 ms for RRF. These are environment-specific measurements; model initialization and dependency provisioning add several seconds.

Semantic E5 is the strongest of the three on this assistant-authored challenge. RRF did not improve semantic retrieval and had weaker negative abstention. Do not select RRF merely because it combines two ranked lists.

## Gated policy calibration

The gated policy was calibrated on a separate 36-case set (24 positive and 12 unsupported requests), then evaluated on the frozen challenge and a previously inspected diagnostic set.

Selected parameters:
- semantic acceptance floor: `0.80`
- relative score band: `0.02`
- lexical reranking weight: `0.50`

| Set | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| Calibration (36 cases) | 0.8750 | 0.7431 | 0.7500 |
| Challenge-v1 (18 cases) | 0.7500 | 0.7500 | 0.5000 |
| Transfer-v1 diagnostic (12 cases) | 0.6875 | 0.5729 | 0.7500 |
| Challenge-v2 (45 cases) | 0.8182 | 0.6056 | 0.8333 |

The workflow returned `status=experimental_only`, `calibration_passed=true` and `generalization_passed=true`. It also explicitly returned `production_ready=false` and `brain_default_enabled=false`.

Challenge-v2 and calibration judgments are assistant-authored, not independently labelled by German-language experts. Transfer-v1 was inspected during development and is diagnostic, not a blind holdout. These scores are preliminary retrieval signals, not evidence of linguistic correctness, citation entailment or educational effectiveness.

## Regression evidence

[Deutsch regression run 49149764144](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49149764144), tested current code revision `be3a2ec804ec45a421f75601ace2f69e22d07224):
- Ubuntu: 140/140 tests passed.
- Windows: 140/140 tests passed.
- Both repository validators passed.
- Both runs reported 86 references, 18 grammar modules, 15 vocabulary modules, 2 schemas, 42 vocabulary packages, 45 retrieval chunks and 12 concept cards.

The small development benchmark still reports Recall@5 and MRR@5 of 1.0; its 14 queries closely match indexed terminology and must not be used as evidence of generalization.

## Current decision

- Keep semantic and gated retrieval experimental. Brain continues using its existing lexical route by default.
- Do not mark the concept cards or retrieval aliases linguistically verified until a qualified reviewer audits them against the referenced IDS grammis material.
- Build a larger independently authored and reviewed benchmark with paraphrases, morphology, ambiguity, adversarial negatives and out-of-domain requests.
- Evaluate citation entailment separately from source identity and retrieval relevance.
- Expand source-backed knowledge depth across the remaining grammar topics and vocabulary modules without copying copyrighted textbook passages or answer keys.
- Only after these steps, consider cross-encoder reranking and S14 private learner memory. Keep private learner records outside Git; no storage provider has been selected.

MAK remained read-only. No private learner records, textbook passages, MAK files or existing automations were modified.


## S13 implementation and benchmark checkpoint — 2026-12-14

Main revision after PR #1: `0df2d46014498dd029d381fdd65e1565c53eea19`. The current corpus contains **81 chunks**, representing **45 parent documents** across **33 topics** (33 atomic base records plus 48 concept-card sections). The earlier 45-chunk statement above referred to the pre-section-aware corpus and is superseded.

Actual merged-main workflow evidence:
- Regression run [49236708898](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49236708898): Windows and Ubuntu passed, 173 tests each.
- Semantic benchmark run [49236708700](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49236708700): passed. E5 tokenizer measured real prefixed inputs with special tokens and no truncation: chunk token counts min 34 / median 80 / p95 176 / max 215; topic representations min 50 / median 85 / p95 456 / max 482 (limit 512).
- On the 33-positive / 12-negative assistant-authored challenge-v2 at topic Recall@5 / MRR@5 / negative abstention: BM25 0.4848 / 0.3965 / 0.5833; semantic E5 0.8182 / 0.6172 / 0.6667; RRF 0.7273 / 0.5000 / 0.4167. These are development diagnostics, not independent validation. The challenge set is assistant-authored and cannot establish generalization or educational correctness.
- Gated-policy calibration reports calibration passed but generalization not independently validated; production readiness and Brain-default enablement remain false.

PR #2 adds exact source-field metadata, explicit `license_unasserted` / local-allowlist / no-redistribution metadata, exact-host HTTPS validation for IDS grammis references, and strict schema rejection of unknown fields in hints/cards. It also enforces E5 `query: ` / `passage: ` prefixes at model entry points and tests source-locator completeness. Regression and semantic checks for the final PR head must be recorded separately from the earlier merged-main evidence.

Remaining S13 gates: qualified independent relevance judgments and citation-entailment review; robust independent/holdout evaluation; review of assistant-authored concept-card accuracy and source claim entailment; production-grade injection/authorization boundaries; complete Brain integration behind gates while lexical remains default. No licensed textbook content, learner data, or external generation is indexed. S14–S18 remain inactive until explicit user authorization after S13 closure.
