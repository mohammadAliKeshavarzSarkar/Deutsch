# S13 — Enriched corpus, semantic retrieval and calibration checkpoint

Date: 2026-12-13. Current checkpoint follows commit `f440eeaf7bdbc0c04a89a9595ca42ea63b385e4a`. The current repository architecture and roadmap were subsequently updated in `13452ced` and `0852ad18`.

## What changed

- `f55ebd8`: assistant-authored German/English retrieval phrases for all 33 current topics (18 grammar, 15 vocabulary).
- `e1f9506`, `9380171`: allowlisted corpus loader, combined source revision hashes, exact topic coverage and metadata validation.
- `532d22f`, `0ea34a7`: BM25 indexes search-only phrases; evidence hits omit `retrieval_text`; provenance checks validate source fields and evidence role.
- `35e0ed1`: E5 passage embeddings use the enriched retrieval representation while tutor evidence remains the original source text.
- `e4d9251`: challenge-v2, 45 assistant-authored queries: one positive per topic and 12 unsupported requests.
- `c5b0eff`, `767f6aa`, `867b64a`, `73a776b`: fail-closed generalization gate, per-candidate semantic acceptance, broader calibration grid and tie-breaking.
- `3457a54`, `894ee39`: 36-case calibration set (24 positive, 12 negative), deduplicated against challenge and diagnostic sets.
- `f440eea`: gated-policy metrics reported for challenge-v1, transfer-v1 and challenge-v2.
- `cc1a6fa`: retrieval scope, evidence separation and review protocol documented in `knowledge/retrieval/README.md`.
- `13452ce`, `0852ad1`: architecture and roadmap updated.

The new phrases are explicitly marked `assistant_authored_unverified` / `needs_human_review`. They are search hints, not teaching definitions or citations. The corpus still has 33 source topics; this improves candidate discovery, not the depth or independent verification of the underlying German knowledge. Prompts, answers, learner data, private records and textbook passages remain excluded.

## Actual offline model comparison

Workflow: [Offline semantic retrieval benchmark run 49148018821](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49148018821), job 151188154442. The pinned multilingual-E5-small model ran locally on CPU; no hosted inference API was used.

### Challenge-v1 — 14 positive, 4 unsupported queries

| Method | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| BM25 | 0.6071 | 0.5595 | 0.5000 |
| Semantic E5 | 0.7857 | 0.7024 | 0.5000 |
| RRF hybrid | 0.7857 | 0.7107 | 0.5000 |
| Gated policy | 0.7857 | 0.6250 | 0.5000 |

### Challenge-v2 — 33 positive, 12 unsupported queries; all 33 topics covered

| Method | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| BM25 | 0.4545 | 0.3571 | 0.6667 |
| Semantic E5 | 0.8182 | 0.5081 | 0.8333 |
| RRF hybrid | 0.8182 | 0.5500 | 0.5833 |
| Gated policy | 0.7879 | 0.5566 | 0.8333 |

Mean per-query latency on this CPU CI runner was approximately 0.07–0.10 ms for BM25, 14–16 ms for semantic E5, and 16–17 ms for RRF. These figures are environment-specific. Model initialization and dependency provisioning add several seconds.

RRF has the same recall as semantic retrieval on challenge-v2 but materially worse negative abstention. The gated policy trades a small amount of recall for stronger abstention. No result proves factual entailment.

## Calibration and policy gate

The policy was selected on a separate 36-case calibration set, not by optimizing against challenge-v2.

Selected parameters:
- semantic acceptance floor: `0.80`
- relative score band: `0.04`
- lexical reranking weight: `0.50`

| Set | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| Calibration (36 cases) | 0.9167 | 0.7049 | 0.7500 |
| Challenge-v1 | 0.7857 | 0.6250 | 0.5000 |
| Transfer-v1 diagnostic (12 cases) | 0.5000 | 0.2750 | 0.7500 |
| Challenge-v2 (45 cases) | 0.7879 | 0.5566 | 0.8333 |

The run returned `status=experimental_only`, `calibration_passed=true`, and `generalization_passed=true`. Critically, it also returned `production_ready=false` and `brain_default_enabled=false`. Transfer-v1 had already been inspected during development and is now diagnostic, not a blind holdout. Challenge-v2 is also assistant-authored and not independently labelled; passing it is only a provisional gate.

## Regression evidence

[Deutsch regression run 49148018745](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49148018745), tested commit `f440eeaf7bdbc0c04a89a9595ca42ea63b385e4a):
- Ubuntu: 134/134 tests passed.
- Windows: 134/134 tests passed.
- Both repository validators: 86 references, 18 grammar modules, 15 vocabulary modules, 2 schemas, 42 vocabulary packages.

## Current decision and remaining work

- Keep the gated policy experimental. Do not enable semantic or hybrid retrieval as the Brain default yet.
- Keep Brain's current lexical path unchanged.
- Have a qualified German reviewer audit the 33 topic-hint sets and the existing grammar/vocabulary prototype content.
- Add source-backed explanatory concept cards with examples, counterexamples and contrasts; preserve source and rights metadata. Do not index commercial textbook text or answer keys.
- Build a larger independently reviewed benchmark, including ambiguous and adversarial queries; evaluate citation entailment separately from source identity.
- Revisit cross-encoder reranking only after corpus depth and evaluation quality improve.
- S14 private learner memory remains separate and planned; no private learner records are stored in Git.

MAK was read-only. No MAK repository changes, learner materials, private records, or existing automations were modified.
