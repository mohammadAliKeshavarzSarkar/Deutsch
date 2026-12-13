# Master Plan v0.9 — roadmap
S01–S02 foundations implemented; official source re-audit pending. S03 textbooks partial (owned editions/pages/access). S04 lexicon partial (rights and data integration). S05 media partial (playback/content). S06 grammar partial (expanded lessons and audit). S07 retention partial (private storage and Anki import). S08 tutor partial (real submissions). S09 competence partial (full mocks and audio). S10 curriculum and publishing foundation implemented; adaptive tutor decisions, rendered pilots and private integration pending. S11 integration, validation and release pending. Prioritize study over engineering. No claim of production readiness.

## Master Plan v0.9 — intelligence extension (approved direction)
Retain S01–S11 and their unresolved educational acceptance gates. S11 historical 99-test baseline recorded in validation/s11-ci-regression.md; current main regression suite has 162 passing tests on Ubuntu and Windows (validation/s16-tutor-context.md). No real learner pilot results yet. Expand architecture before release v1.0.

| Sprint | Objective | State |
| --- | --- | --- |
| S12 | Deutsch Brain, explicit intent and evidence routing | Brain v0 validated; current integrated regression suite: 162 tests on Windows and Ubuntu |
| S13 | Hybrid RAG, provenance, source authorization, retrieval benchmark | BM25, offline E5, RRF, provenance, 33-topic search hints, 12 source-linked grammar concept cards and 45-query challenge implemented; gated policy experimental only (validation/s13-calibration.md); Brain default remains lexical; independent review and deeper source-backed knowledge expansion pending |
| S14 | Private persistent learner memory and lifecycle | Encrypted local snapshot adapter, strict schema, revision checks and encrypted backup/restore/delete prototype implemented; key-vault UX, concurrency, consent and learner-pilot validation pending |
| S15 | German knowledge depth and source audit | Public URL/topical relevance audit completed for 12 IDS grammis-linked grammar cards; G08 connector nuance corrected and source references expanded. Independent claim-level linguistic review and coverage of the remaining 21 topics pending |
| S16 | Tutor orchestration, grounded lesson and feedback generation | Structured, schema-validated explanation and correction reference-context prototype implemented; correction retrieval uses confirmed error codes only and excludes learner text. Actual lesson generation, expert review and linguistic grading remain out of scope |
| S17 | AI evaluation: grounding, retrieval, linguistic and educational quality | Planned |
| S18 | Real learner validation, release review | Planned |

See architecture/brain.md for current interfaces and explicit limits. Do not equate catalogue retrieval with semantic RAG or passing tests with tutoring efficacy. No paid backend or storage provider selected. Preserve MAK, approved R8 visual direction and existing automations unchanged.
