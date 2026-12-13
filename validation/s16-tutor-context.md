# S16 — Grounded tutor context-pack prototype

Date: 2026-12-13. Tested revision: `29e8a1cba91c2cbb05b9c8faeeba29bef32dc2f8`.

## Implemented

- `knowledge/tutor/context-pack.schema.json` defines a strict, versioned reference-context contract with unique topics, source provenance, review status, source URLs and explicit teaching constraints.
- `scripts/tutor_context.py` builds local explanation context from the user's objective and groups evidence chunks by unique learning topic. Base repository modules and assistant-authored concept cards remain distinct.
- Correction context maps only confirmed error codes through `knowledge/tutor/error-map.json` to module IDs. It never submits learner answers, original spans, assignment text or free-text feedback to the retrieval index, and none of those fields appear in the context pack.
- Search-only aliases are removed before evidence is returned. Each chunk preserves ID, document, locator, revision, origin, access status, review status and source references.
- `brain.grounded_decision` now returns the structured context pack and tutor handoff. No external model inference is called.

## Automated verification

[Deutsch regression run 49152911466](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49152911466), tested the revision above:

| Runner | Result | Repository validator |
| --- | ---: | --- |
| Ubuntu | 162/162 tests passed | passed |
| Windows | 162/162 tests passed | passed |

Both validators reported 86 references, 18 grammar modules, 15 vocabulary modules, 4 schemas, 42 vocabulary packages, 45 retrieval chunks and 12 concept cards.

The new tests cover:
- unique-topic grouping of base and concept-card evidence;
- exclusion of retrieval aliases from evidence text;
- Brain explanation handoff and no-match abstention;
- correction retrieval using only confirmed error codes and mapped topic IDs;
- exclusion of learner submissions, original spans and free-text feedback from correction context;
- rejection of unknown error codes and invalid inputs.

## Explicit limits

- A context pack is not a generated lesson, answer key or finished correction.
- No automatic linguistic grading, mastery inference, official TestDaF score or retention update is performed.
- Concept cards remain `needs_human_review`; source URL accessibility does not establish claim-level entailment or linguistic correctness.
- The current explanation route uses local BM25 retrieval. The separate E5 and gated hybrid experiments remain experimental and are not enabled as Brain default.
- Context packs are local reference objects; no hosted model, cloud retrieval, learner-data storage or tutor UI is connected.
- A human/model tutor must inspect source relevance, formulate the explanation, accept valid alternatives and distinguish errors from style suggestions.

## Promotion gates

Before connecting a generative tutor, complete independent German-language review of source-backed cards, claim-level source mapping, citation-entailment evaluation, a larger independently authored challenge set, adversarial privacy tests, model-output safety tests and a real learner pilot. Do not enable automatic grading or mastery updates until educational validity has been established.
