# S13 — Manual automation run: lexical RAG baseline

Date: 2026-12-13. Starting main: `fdb58eb2e0e2c16e2631ea4ba9ace651e1ede5fd`. The user requested an immediate execution of the saved Deutsch Intelligence Development task; run_now returned an inline run. This records the actual manual execution, not evidence that a future hourly trigger has fired.

## Completed
- `4ad1396`: allowlisted corpus (18 grammar and 15 vocabulary chunks) with stable IDs, locators, normalized source SHA-256, public/original provenance and prototype status. Excludes exercise prompt/answer fields, private files and textbooks.
- `25ceaae`: deterministic BM25, German Unicode case-folding, topic/domain filters, zero-match abstention and citation membership/exact provenance checks.
- `9c37ed4`: 14 manually authored development queries and relevance judgments, Recall@5 and MRR@5.
- `14e8b80`: Brain explanation route through grounded_decision; references are data, not instructions; textbook/media verification gates remain unchanged.
- `2f70a36`: eight regression tests covering corpus, tokenization, filters, abstention, altered provenance, validation, Brain integration and benchmark.

All five files were read back after writing.

## Actual CI evidence

Tested revision: `2f70a360fd346ca93c3be602c0a673b5c618bb07`.
[Actions run 49145002379](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49145002379).

| Runner | Job | Result | Runtime |
| --- | --- | --- | --- |
| Ubuntu | 151178506814 | 115/115 passed | 0.101 s |
| Windows | 151178507068 | 115/115 passed | 0.101 s |

Both jobs completed successfully. Both logs reported 33 chunks, 14 queries, Recall@5 = 1.0, MRR@5 = 1.0; repository validation: references 86, grammar 18, vocabulary 15, schemas 2, vocabulary_packages 42.

## Limits and next work

This is a small lexical development benchmark with queries largely reflecting indexed terminology; it is not an independent or representative measure of general search quality. Citation validation establishes identity/provenance, not semantic entailment or prompt-injection immunity. Corpus labels are repository prototype metadata, not independently verified linguistic facts or legal determinations. No semantic embedding model, hybrid fusion, private corpus, external generation, persistent memory or learner evaluation implemented by this run. No private learner/textbook content indexed. No paid backend selected. No learning artifact produced; MAK and existing other automations unchanged.

Next: expand and freeze a harder relevance benchmark (paraphrases, ambiguity, German morphology and negative queries), inspect real local multilingual embedding options and implement only a usable, rights-compatible backend; compare lexical/semantic/hybrid methods with measured retrieval and latency, enforce evidence boundaries and update Brain/tutor interfaces. Then continue S14.
