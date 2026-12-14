# S13 — Independent evaluation intake and acceptance checkpoint

Date: 2026-12-14. Baseline: `76560f95e5e93981095a0f74d681a4c39edf15e3`. Status: independent evidence unavailable; S13 remains open. Evaluation-only change; no retrieval or Brain routing change, no new dependencies.

## Research and decision

Main is identical to the independent review revision. All eight existing PRs were closed and the open-issues endpoint returned no items at initialization. Regression [49252556342](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49252556342) completed 182 tests on each of Ubuntu (6.583 s) and Windows (10.851 s); validators passed. Offline model run [49252556264](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49252556264), job 151526015926, completed successfully. These are historical CI logs retrieved for the exact baseline, not a local rerun.

| Challenge-v2 method | Recall@5 | MRR@5 | Negative abstention |
| --- | ---: | ---: | ---: |
| BM25 | .4848 | .3965 | .5833 |
| E5 | .8182 | .6172 | .6667 |
| RRF | .7273 | .5000 | .4167 |
| Gated baseline | .8182 | .6172 | .6667 |
| Topic balance | .8182 | .6172 | .6667 |
| Strict corroboration | .5455 | .4303 | .8333 |
| Section/topic expansion | .7879 | .5631 | .6667 |

Calibration (24 positive/12 negative) selected floor .80, band .60, lexical weight 0; recall .8750, MRR .7389, abstention .8333. The inspected v2 set (33 positive/12 negative) has four rank cutoffs, two missing candidates, four unsupported accepts. Expansion adds a rank cutoff, no abstention gain; corroboration loses nine positive hits for two fewer unsupported accepts. Mixed diagnostic: four positive/four negative, recall .5000, MRR .5000, abstention .0000; two complete hits, one positive abstention, one cutoff, four unsupported accepts. Mixed labels evaluate retrieval only, not authorization or injection resistance. All judgments are assistant-authored. Do not tune on these sets and call the result blind. Existing gate is experimental_only; no semantic promotion.

Hypothesis: separating externally authored questions, qualified judgments and a sealed evaluation from development will make the next policy comparison interpretable and reduce leakage. This iteration changes the evaluation procedure, not scores; independent generalization remains unmeasured.

## Collection and separation

Use blank [question intake](s13-review-questions.csv) and [judgment intake](s13-review-judgments.csv) copies **outside Git**, held by an independent custodian. The public templates contain no answers, questions, personal identifiers or reviewed data. Never commit a filled blind sheet, real learner submissions, private textbooks/keys, confidential notes or identifying reviewer details. Use original fictional questions or consented, sanitized questions; do not copy licensed exercises. No AI question generation or AI labeling in the independent set. AI-assisted cases are development only. No reviewer has been recruited or verified at this checkpoint.

1. Recruit independent question authors (German learners/teachers not involved in retrieval tuning) and at least two qualified German-language judges (e.g. DaF/DaZ teacher or German linguistics specialist). Record pseudonymous codes, qualification and independence attestations with custodian, not in public Git. Separate authoring and judging wherever practical. No exposure to corpus labels, hints, challenge questions or model outputs during question authoring.
2. German-first author instructions: Formulieren Sie eigene, natürliche Fragen zum Deutschlernen auf B2–C1-Niveau, auch Fragen, die das System nicht beantworten sollte. Verwenden Sie keine Lehrbuchaufgaben, personenbezogenen Daten oder KI-generierten Fragen. Notieren Sie Teilfragen und Mehrdeutigkeiten getrennt. Keep author's expected intent private; never show expected topics or benchmark cases to authors.
3. Before any tuning, allocate entire author/paraphrase families to mutually exclusive development, calibration or blind partitions; custodian checks normalized duplicates and semantic near-duplicates across partitions and existing public fixtures. Reassign or exclude overlap before sealing. Development supports error analysis; calibration selects one policy; blind remains unseen by developers. Current 14-query baseline, v1, transfer, v2 and mixed cases are permanently non-blind.
4. Proposed first independently authored blind pilot: at least 60 cases (40 fully supported including natural paraphrases/morphology, 20 unsupported including missing grammar coverage, unrelated requests and instruction-like requests). Include ambiguity and mixed supported/unsupported requests as a separately reported additional stratum, not as false single-label positives. Aim for all 33 topics across supported items where feasible; report actual topic and author coverage. Collect separate independent calibration cases, not drawn from blind. These targets are proposals, not established promotion thresholds or statistical guarantees.
5. Freeze repository SHA, corpus revision and model revision, candidate window, k, preprocessing, policy parameters, metrics, sample counts, thresholds and judge rubric before opening the blind set. Custodian stores UTF-8 exports and SHA-256 digests with timestamps in a private manifest. No blind questions, labels or per-case output given to developers before the chosen policy is evaluated. If a blind result informs a change, retire it as diagnostic and obtain a new sealed set. A digest is integrity evidence, not proof of independence.

## Relevance and answerability rubric

Judges see only the sanitized question and fixed allowlisted evidence snapshot (actual text, no aliases), not ranking scores, method, or one another's judgments. Independently enumerate relevance across all 33 topic representations for each query; for supported topics inspect actual candidate chunks and identify exact IDs and locators, not just titles. With 81 chunks this is feasible; if not exhaustively assessed, record unjudged candidates, do not call them irrelevant. Use one judgment row per case/intent/evidence item/judge. Grades: 0 unrelated, 1 related but insufficient, 2 directly relevant to the specific intent. Answerability: supported, partial, unsupported, ambiguous, uncertain. Grade 2 does not certify linguistic accuracy or entailment. For unsupported cases record a case-level row with blank evidence ID, explicit unsupported judgment and rationale; only after scope review. For ambiguity, record plausible interpretations and whether clarification is required; for mixed cases give each sub-intent an ID and supported/unsupported status. Do not flatten a partly supported request into a fully supported one.

Adjudicate disagreement with a third qualified reviewer or documented consensus; retain original judgments privately. Unresolved/uncertain rows remain unjudged and excluded from binary gold, with counts and reasons reported. Agreement and adjudication rates must be reported. Derive topic IDs only from adjudicated grade-2 evidence for fully supported cases. Existing scorer expects canonical IDs such as grammar:G02; verify exact IDs against frozen corpus. Empty gold means genuinely unsupported, never missing judgment. Keep ambiguity/mixed cases separate and evaluate per-intent coverage and unsupported sub-intent acceptance; do not pass them silently to the binary evaluator.

## Execution and decision rules

Custodian runs unchanged lexical, E5, RRF and the single frozen candidate policy against identical query sets and corpus. Gold is evaluation-only; do not use it to pick filters or pass it to retrieval. Record top-k unique topic Recall/MRR, negative abstention with counts, positive abstention, candidate recall before policy, failure classes, and chunk-level direct relevance/precision; report by stratum and uncertainty (e.g. Wilson intervals for proportions; paired query-level bootstrap for differences). Keep raw scores separate and never interpret cosine as probability. Topic recall cannot measure citation support. Evaluate actual Brain context separately because its default path uses chunk BM25, not the benchmark's topic BM25. Freeze promotion criteria with owner before blind access; current calibration floors .5 recall/.75 abstention are not production criteria. No independent pass or promotion can occur until thresholds, independent judgments, and all applicable S13 gates are satisfied. Existing lexical default remains unchanged.

## Claim review intake

[Claim candidate register](s13-claim-review.csv) is an assistant-generated inventory of 157 candidate spans from all 12 existing cards at blob `711cdad003d41051d6f633c0a10e4068bb9f1afb`. Sentence/item segmentation is a convenience, not atomic claim extraction or source verification. Reviewers split compound spans into one row per atomic claim, retaining candidate ID and exact field/item; complete atomic_claim, reviewed_source_url and source_locator (section/paragraph; short supporting paraphrase in review_notes), citation_support (supported/partial/contradicted/not_found/uncertain), linguistic_correctness (correct/qualified/incorrect/uncertain), educational_usefulness (appropriate/revise/uncertain), reviewer code/date/notes. Candidate URLs are inherited card-level references, not verified support. Source identity is separately established by existing corpus metadata; retrieval relevance is separately judged above. Examples and error descriptions need linguistic and pedagogical review even where no external quotation is required. Do not paste copyrighted passages. Preserve card status needs_human_review until qualified review. Potential issues to inspect first: G03 location vs movement explanation, G08 connector classification and register, G14 scope of infinitive functions, G15 collocation/register and functional-verb distinction. These are review hypotheses, not confirmed errors. Earlier topical source checks are recorded in [source audit](s15-source-audit.md); no fresh IDS page/claim audit was performed here.

## Integration and acceptance

| Gate | State at baseline |
| --- | --- |
| Corpus allowlist, source identity, rights metadata, token/chunk limits | Implemented; CI verified |
| Lexical Brain default and context provenance | Implemented; CI verified; no-match route exists, nonempty candidates are not proof of relevance |
| Semantic/RRF/gated policies | Experimental; CI diagnostics only |
| Unsupported/ambiguous/mixed query reliability | Partial; observed false accepts; mixed retrieval test is not intent authorization |
| Independent relevance and blind generalization | Blocked: no independent authors/judges/custodian or sealed set |
| Claim-level source support/linguistic correctness | Pending; candidate register only |
| Educational usefulness and real learner cycle | Not independently demonstrated |
| S13 completion and later milestones | Not authorized; keep open |

Next: owner arranges independent reviewer/custodian participation and agrees acceptance thresholds before blind execution. In parallel use public development cases for targeted Brain/context boundary tests, not threshold tuning on v2. No private data, corpus expansion, policy or framework changes. No S14–S18 work.

MAK consulted read-only at 3d9eee032b9b048632c9a8c9266aa862b405812b: AGENTS.md, README.md, standards/academic-quality.md, standards/source-integrity.md. These are technical evaluation records and CSV intake templates, not learner-facing production materials; no visual design/export or render claim. This iteration's evidence is file structure/readback and any separately reported CI on its exact revision, not new benchmark results.
