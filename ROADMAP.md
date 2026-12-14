# Master Plan v0.9 — roadmap

> **Active gate: S13 Advanced RAG only.** S13 must meet its technical, chunking, retrieval, provenance, integration and evaluation acceptance criteria and receive explicit user authorization before any subsequent milestone is advanced. S14–S18 entries below are historical repository state/planning only; no work on them is authorized while S13 remains open.
S01–S02 foundations implemented; official source re-audit pending. S03 textbooks partial (owned editions/pages/access). S04 lexicon partial (rights and data integration). S05 media partial (playback/content). S06 grammar partial (expanded lessons and audit). S07 retention partial (private storage and Anki import). S08 tutor partial (real submissions). S09 competence partial (full mocks and audio). S10 curriculum and publishing foundation implemented; adaptive tutor decisions, rendered pilots and private integration pending. S11 integration, validation and release pending. Prioritize study over engineering. No claim of production readiness.

## Master Plan v0.9 — intelligence extension (approved direction)
Retain S01–S11 and their unresolved educational acceptance gates. S11 historical 99-test baseline recorded in validation/s11-ci-regression.md; current main regression suite has 162 passing tests on Ubuntu and Windows (validation/s16-tutor-context.md). No real learner pilot results yet. Expand architecture before release v1.0.

| Sprint | Objective | State |
| --- | --- | --- |
| S12 | Deutsch Brain, explicit intent and evidence routing | Brain v0 validated; current integrated regression suite: 162 tests on Windows and Ubuntu |
| S13 | Hybrid RAG, provenance, source authorization, retrieval benchmark | Section-aware chunking: 81 chunks / 45 parent documents / 33 topics; BM25, local E5, RRF and gated-policy comparisons; exact source fields and explicit no-license/no-redistribution metadata; exact-host source allowlist and strict hint/card schemas. Semantic/gated methods remain experimental; independent relevance/citation review, stronger holdout design and source-backed review remain open. See validation/s13-rights-hardening.md. |
| S14 | Private persistent learner memory and lifecycle | Encrypted local snapshot adapter, strict schema, revision checks and encrypted backup/restore/delete prototype implemented; key-vault UX, concurrency, consent and learner-pilot validation pending |
| S15 | German knowledge depth and source audit | Public URL/topical relevance audit completed for 12 IDS grammis-linked grammar cards; G08 connector nuance corrected and source references expanded. Independent claim-level linguistic review and coverage of the remaining 21 topics pending |
| S16 | Tutor orchestration, grounded lesson and feedback generation | Structured, schema-validated explanation and correction reference-context prototype implemented; correction retrieval uses confirmed error codes only and excludes learner text. Actual lesson generation, expert review and linguistic grading remain out of scope |
| S17 | AI evaluation: grounding, retrieval, linguistic and educational quality | Planned |
| S18 | Real learner validation, release review | Planned |

See architecture/brain.md for current interfaces and explicit limits. Do not equate catalogue retrieval with semantic RAG or passing tests with tutoring efficacy. No paid backend or storage provider selected. Preserve MAK, approved R8 visual direction and existing automations unchanged.
