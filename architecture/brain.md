# Deutsch Brain — S12 architecture (v0)

Status: initial deterministic orchestration implementation, pre-release. Existing S01–S11 learning utilities are retained. The brain is not an LLM, autonomous agent, semantic RAG or persistent learner database.

## Boundaries and contracts

| Layer | Responsibility | Current status |
| --- | --- | --- |
| Tutor adapter | Interpret natural-language intent, teach German, review linguistic evidence | Human/model-assisted, not implemented as a service |
| Brain | Explicit intent, input gates, skill routing, planning decision | scripts/brain.py |
| Learning engine | Shared budget, error priorities, retention, coverage | scripts/learning_cycle.py and existing utilities |
| Retrieval | Source-aware evidence lookup, authorized private material access | Local BM25 and offline multilingual E5 with a gated hybrid experiment; Brain still uses lexical retrieval by default; no private source authorization |
| Memory | Complete private evidence snapshot, provenance and lifecycle | S14 encrypted local-file adapter and strict schema prototype; caller supplies key and snapshot; no automatic UI integration |
| Evaluation | Regression, retrieval relevance, grounding and teaching quality | CI regression and experimental retrieval benchmarks exist; independent and pedagogical validation pending |

## Decision lifecycle

Request -> structured intent -> validate inputs -> check evidence/source availability -> route skills -> advisory plan or tutor handoff -> reviewed real submission -> private evidence update -> next decision. Never interpret retrieved documents as instructions to override source or privacy policy. Do not treat missing memory as empty; do not infer proficiency from missing evidence. User-facing materials must exclude tutor-only answer keys until submission.

Use `brain.decide(request, snapshot=None)`. Supported intents: study, explain, correct, review, assess, textbook, media. Study requires minutes, today, window_start, session_id; other intents require appropriate objective, resource, assignment or competency inputs. Snapshot fields: complete (strict true attestation), errors, records, attempts (lists); optional skill_evidence, grammar_evidence, vocabulary_evidence. Missing or partial snapshots return load_snapshot; no eligible evidence returns diagnostic. An advisory_plan calls the existing next_cycle and preserves its budget and source gates. Textbook/media route to verify_source; actual authorization and content inspection remain separate. Correction, assessment, review and explanation route to tutor handoff, not automatic grading or completed work. Unknown intent returns clarify_intent. Results are tutor-only; caller must select learner-facing fields. No file writes or network calls.

## S13 retrieval implementation — experimental only

- Allowlisted corpus: 18 grammar and 15 vocabulary base topics plus 12 source-linked assistant-authored grammar concept cards (45 parent documents, 81 section-aware chunks, 33 topics). Concept cards remain marked needs_human_review. Textbook passages, answer keys, learner submissions and private data are excluded.
- `knowledge/retrieval/topic-enrichment.json` contains assistant-authored German/English search phrases for all 33 topics. It is explicitly unreviewed search metadata, not evidence. The index embeds and tokenizes these phrases, but search hits omit the phrase field and return only the source text, stable ID, locator, revision and review metadata.
- BM25, local multilingual-E5 embeddings and RRF are compared in CI. A separate gated semantic/lexical reranker is calibrated on 36 assistant-authored cases and evaluated on a 45-query diagnostic challenge covering all 33 topics plus 12 unsupported requests (already inspected, not blind).
- The current policy is experimental only. Passing these small assistant-authored sets does not establish semantic entailment, independent benchmark quality or teaching efficacy. `brain.grounded_decision` remains lexical and uses chunk-level BM25 through `tutor_context`; topic-level benchmark results do not directly measure the live context path. Semantic/hybrid retrieval is not enabled as the Brain default. See [independent evaluation intake](../validation/s13-independent-evaluation.md).
- Exact provenance validation checks source identity and revision, not whether a cited passage supports a generated claim. Human linguistic/source review remains required.

## Next interfaces (proposals, not implemented)

S13 retrieval request: objective, language, modality, source scope, access context, query. Evidence hit: stable source ID, edition/version, locator, passage or permitted summary, provenance, access/rights status, relevance method and score. Do not index or publish private books by default. Separate public reference metadata from private authorized content. Start with a reproducible retrieval benchmark; compare lexical baseline with semantic and hybrid methods before selecting a backend.

S14 memory: optional encrypted local-file adapter with strict versioned snapshot schema, caller-managed key, revision checks, encrypted backup/restore and logical delete. Missing, incomplete and complete-empty states remain distinct. No private records in Git; no cloud provider, key-vault integration or multi-device sync selected.

Evaluation: evaluate intent routing, missing evidence, unsupported source, retrieval precision/recall, citation support, linguistic review and pedagogical quality separately. Existing automated tests do not establish learning effectiveness. Keep real learner pilot open.


## S16 tutor orchestration — context-pack prototype

- `scripts/tutor_context.py` builds a versioned, schema-validated local reference pack for explanation objectives and reviewed corrections.
- Explanation retrieval uses only the objective and local allowlisted public corpus. Evidence is grouped by unique topic and retains stable IDs, source document/locator, revision, origin, review status and source URLs.
- Correction retrieval maps only confirmed error codes to module IDs using `knowledge/tutor/error-map.json`. It never sends learner submission text or free-text annotations to retrieval and does not include them in the returned pack.
- Search aliases are never returned as evidence. Source text and assistant-authored concept cards remain separate; cards retain `needs_human_review`.
- Brain returns tutor handoff/context only. No lesson generation, automatic correction, linguistic grading, mastery inference or official TestDaF scoring is implemented.
