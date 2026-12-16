# S13 evaluation — review of live Brain lexical diagnostics PR

Date: 2026-12-16  
Reviewed PR: [#12 — S13: add live Brain lexical regression diagnostics](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/pull/12)  
Base main SHA: `a75be6a24215c730caf4e9914e645333cf2a657a`  
Latest reviewed head at this checkpoint: `e829503003b1e4968cc05fff15aa6330dc1526df`  
Scope: independent code/evaluation-workstream review of the test design and exact-head CI evidence. No runtime code, retrieval policy, threshold, corpus or test file was modified by this evaluation branch.

## Review conclusion

**Not yet ready for merge.** The PR adds useful live-path diagnostics, but the last available exact-head CI results belong to the preceding commit and failed. The latest commit corrects both identified test-fixture problems, but a new workflow result for `e829503003b1e4968cc05fff15aa6330dc1526df` was not yet visible when this review record was written. Do not treat the latest patch as passing until Ubuntu and Windows both complete successfully on that exact SHA.

## What the tests exercise

The new tests call `grounded_decision({"intent": "explain", "objective": ...})`, which routes through tutor context and the local lexical index. They cover:
- two natural German query forms for G03 and G08;
- an unrelated negative intended to exercise no-match abstention;
- a keyword-overlap negative that returns a candidate but must remain a tutor handoff;
- a mixed supported/unsupported request;
- rights/source-field preservation at the final Brain context boundary.

The PR correctly states that a returned reference is only a candidate, not an answerability verdict. It also correctly states that mixed-intent decomposition is not implemented.

## Findings and corrections

### 1. Source-field representation mismatch — corrected

At head `7fe2a5cee9461cf3cb0eb29f4767b44259251a82`, the provenance test compared the returned `source_fields` list directly with the raw index's tuple. The first CI run failed on both operating systems. Commit `4aca85e4abd7aac07bf84bdcb1b0a6c0ea4787d4` normalizes the raw tuple to a list before equality comparison. This correction is appropriate.

### 2. Raw comparison was narrower than the live Brain retrieval — corrected

At head `4aca85e4abd7aac07bf84bdcb1b0a6c0ea4787d4`, the test built its raw comparison set with `topic="G03"`, but the live Brain query was unfiltered and also returned a G04 distinction chunk. The assertion therefore failed because the two retrieval scopes differed, not because rights metadata was lost. Commit `e829503003b1e4968cc05fff15aa6330dc1526df` changes the raw comparison to the same unfiltered query. This is the correct test design: compare every returned Brain reference against the corresponding raw candidate from the same query scope.

### 3. The first “unrelated negative” was not actually a no-match fixture — corrected, pending CI

The query “Welche Eigenschaften haben supraleitende Qubits bei Quantenverschränkung?” returned `tutor_handoff` at head `4aca85e4abd7aac07bf84bdcb1b0a6c0ea4787d4`, so it was not a valid zero-candidate fixture. It may have overlapped with generic corpus vocabulary. The latest commit replaces it with “Wie schmeckt eine reife Mango im Hochgebirge?”. This is a better candidate negative, but only exact-head CI can confirm that it yields `insufficient_reference` on both platforms.

### CI evidence observed

- Run [49781245500](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49781245500), head `7fe2a5cee9461cf3cb0eb29f4767b44259251a82`: Ubuntu and Windows failed. The source-fields type mismatch and no-match fixture failure were present.
- Run [49781340452](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49781340452), head `4aca85e4abd7aac07bf84bdcb1b0a6c0ea4787d4`: Ubuntu and Windows failed. The remaining failures were the unfiltered Brain result vs topic-filtered raw comparison, and the same no-match fixture issue.
- The latest reviewed head is `e829503003b1e4968cc05fff15aa6330dc1526df`. No workflow run for this exact head was visible at the time of this record.

## Interpretation limits

1. **Mixed intent:** the current test verifies that Brain returns a tutor handoff and does not generate `lesson_text`. It does not show that Brain identifies the supported and unsupported sub-intents separately, marks the partial coverage, or prevents a downstream tutor from overextending G03 evidence to the quantum-physics clause. The docstring and PR body acknowledge this; keep it an open S13 blocker.
2. **Keyword overlap:** the test verifies candidate-only handoff and no automatic lesson generation. It does not prove that the retrieval layer recognizes the query as unsupported, because the current Brain has no answerability classifier. Do not report this as negative-abstention success.
3. **Supported paraphrases:** the tests establish that the current corpus returns a topic candidate for these particular strings. They do not establish claim-level source entailment, German linguistic correctness, or independent learner relevance.
4. **Provenance:** exact equality of rights fields and source_fields at the final context boundary is a useful contract test. It is not a legal review or claim-level citation entailment test.
5. The CI log still reports the existing assistant-authored challenge benchmark's lexical negative-abstention metric as 0.5. This PR does not change that policy or result. A single no-match fixture cannot substitute for broader negative-query evaluation.

## Required next checks

- Confirm the exact PR head is `e829503003b1e4968cc05fff15aa6330dc1526df`.
- Wait for a new `Deutsch regression` run on that exact head.
- Require both Ubuntu and Windows unit suites to pass, then confirm repository validation is not skipped.
- If the mango query still returns a candidate, inspect its exact hits and select a genuinely zero-overlap fixture; do not loosen the no-match assertion.
- Keep the lexical production default unchanged and do not merge without explicit owner approval.

This review is evaluation-workstream output, not independent linguistic review and not authorization to merge or advance beyond S13.
