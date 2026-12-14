# S13 — Rights, provenance and tokenizer hardening

Date: 2026-12-14. Scope: S13 only.

## Implementation in PR #2

- Each chunk preserves `source_fields` as exact originating JSON fields. Atomic grammar/vocabulary records remain one chunk; concept-card sections retain one source field each.
- Rights metadata is explicit and conservative: `rights_status=license_unasserted`, `indexing_basis=repository_local_allowlist`, `redistribution_allowed=false`. `access=public` means repository visibility, not a license grant.
- Concept-card source references are parsed as URLs and must use HTTPS with the exact hostname `grammis.ids-mannheim.de`; lookalike suffix domains, credential-bearing URLs and nonstandard ports fail closed.
- Hint and concept-card schemas reject unknown keys, preventing extra instruction-like metadata from silently entering the corpus.
- The corpus audit validates rights/source-field metadata and reports rights distributions. Citation integrity checks automatically include the new immutable metadata fields.
- E5 entry points require `query: ` or `passage: ` prefixes. Tokenizer checks include special tokens, do not truncate, and fail closed above 512. The existing CI audit executes against the pinned local multilingual-E5-small model; no hosted inference is used.
- Atomic grammar record locators now enumerate every indexed field, including the error category.

## Verified CI evidence for initial PR head

PR: https://github.com/mohammadAliKeshavarzSarkar/Deutsch/pull/2

Initial PR head: `780cb277d6cf9e047cae629464a71813a8b56637`.
- Regression run [49240272801](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49240272801): Ubuntu and Windows passed, 174 tests each; repository validators passed.
- Offline semantic benchmark run [49240272674](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49240272674): passed; pinned local model download, chunk/token audit, retrieval comparison and calibration/diagnostic evaluation completed.
- The follow-up PR head adds E5 prefix enforcement and locator coverage. Its exact CI results must be recorded after those workflows finish; the initial PR-head checks do not prove the follow-up head.

## Known limitations — S13 remains open

- All relevance/calibration/challenge judgments are assistant-authored; no independent qualified German-language reviewer has supplied relevance or citation-entailment judgments.
- Challenge-v2 is diagnostic, not a blind holdout. Do not describe the reported metrics as independent generalization.
- Semantic E5 has better Recall@5 than BM25 on the current assistant-authored challenge, but negative abstention is only 0.6667. RRF underperforms semantic-only on this challenge. This does not justify switching Brain away from lexical default.
- Source identity/revision validation does not establish claim-level semantic entailment. The model/tutor generation layer is not enabled by this retrieval prototype.
- The 12 assistant-authored grammar concept cards remain `needs_human_review`; the public IDS grammis references have not been independently audited claim by claim.
- No private textbook, answer key, learner submission or personal record is indexed. Repository visibility does not assert third-party redistribution rights.

## Next S13 work

1. Complete PR #2 checks on its final head and read back the exact merged commit if merged.
2. Build independently authored and qualified-reviewed relevance and citation-entailment sets; until then keep independent-validation gate blocked.
3. Improve negative abstention and morphology/paraphrase/ambiguity diagnostics without tuning on holdouts.
4. Verify Brain integration gates and prove lexical remains default.
5. Update the acceptance record only from real checks and independent review evidence.

No work on S14–S18 is authorized or performed by this checkpoint.
