# S13 engineering record — live Brain lexical regression diagnostics

Date: 2026-12-16  
Base main SHA: `a75be6a24215c730caf4e9914e645333cf2a657a`  
Code/test head verified by CI: `e829503003b1e4968cc05fff15aa6330dc1526df`  
PR: [#12 — S13: add live Brain lexical regression diagnostics](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/pull/12)

## Problem and hypothesis

The existing Brain regression suite did not exercise a small set of realistic live-path cases together: natural German paraphrases, unrelated no-match queries, misleading keyword overlap, mixed supported/unsupported requests, and preservation of rights metadata through the final tutor context.

Hypothesis: a few repository-owned natural-language fixtures calling `grounded_decision` end-to-end can make the current lexical handoff boundary and known limitations reproducible without changing retrieval policy.

## Changes

Added `scripts/test_brain_retrieval_regressions.py` with six tests:
1. Natural G03 paraphrase: Wechselpräpositionen, Ortsangabe and Richtungsangabe.
2. Natural G08 paraphrase: `obwohl` vs `trotzdem` in sentence structure.
3. Unrelated negative: a mango question that has no local corpus candidate and must return `insufficient_reference`.
4. Keyword-overlap negative: a question about connectors in quantum computers retrieves a G08 candidate but remains `tutor_handoff`, with no generated lesson and no verified source-access claim.
5. Mixed supported/unsupported request: G03 material may be retrieved, but Brain remains a tutor handoff and does not generate lesson text.
6. Rights/provenance: rights fields and source_fields in each returned Brain reference equal the corresponding raw unfiltered retrieval hit.

No runtime source, ranking method, score threshold, corpus, model, dependency, production route, or Brain default was changed. Only repository-owned query strings and existing local allowlisted knowledge were used.

## Verification

Exact tested code head: `e829503003b1e4968cc05fff15aa6330dc1526df`.

GitHub Actions [run 49781923519](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49781923519):
- Ubuntu job `153367072838`: 190 tests passed; repository validation passed.
- Windows job `153367072345`: 190 tests passed; repository validation passed.
- Both jobs completed successfully. No test or validation step was skipped.

Test-fixture corrections made before the passing head:
- Normalize raw `source_fields` tuple to the list shape returned by tutor context.
- Compare returned Brain references against the same unfiltered query scope used by Brain; the previous topic-filtered raw set incorrectly excluded a G04 candidate returned by the live query.
- Replace a purported unrelated query that had lexical overlap with a genuinely no-match natural query. The original fixture failed with `tutor_handoff`; the replacement passed the exact-head CI.

The existing CI log also reports the pre-existing assistant-authored lexical challenge metric (14 queries, 4 negatives) with negative abstention `0.5`. This PR does not improve or retune that metric. The small no-match test is a regression fixture, not evidence of general negative-query reliability.

## Observed behavior and unresolved gates

- Natural G03 and G08 queries retrieve local candidates and return `tutor_handoff`; this is retrieval evidence only, not claim entailment or independent relevance.
- The keyword-overlap negative returns a G08 candidate. Brain does not automatically answer it; it hands off with an explicit instruction to check relevance and source support. This demonstrates that keyword overlap remains possible and is not an abstention pass.
- The mixed query returns G03 candidate material while also containing an unsupported quantum-physics clause. Brain does not decompose the request into sub-intents or label partial answerability. The test only verifies no Brain-generated lesson and safe tutor handoff; it does not prove a downstream tutor cannot overextend the candidate. Mixed-intent handling remains an open S13 blocker.
- The returned rights metadata is preserved at the Brain/tutor-context boundary. This does not establish claim-level citation entailment or legal licensing.
- Semantic/E5/RRF policies remain experimental; lexical remains the production default.

## Next action

Wait for owner review of PR #12. If no new reproducible S13 defect or review request appears, do not add duplicate fixtures. Mixed-intent decomposition and stronger unsupported-query handling require a separately scoped design and owner approval before any production change. Do not merge this PR without explicit authorization.
