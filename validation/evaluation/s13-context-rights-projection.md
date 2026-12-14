# S13 evaluation — rights metadata lost at Brain reference boundary

Date: 2026-12-14. Exact main: 981551e761e19a954d95b37ca93659705a8c5a33. Static review, not independent linguistic evidence. Severity: medium; blocks claiming end-to-end rights metadata preservation, not evidence of actual unauthorized redistribution.

## Evidence
- scripts/rag_corpus.py Chunk declares rights_status=license_unasserted, indexing_basis=repository_local_allowlist, redistribution_allowed=False and source_fields. scripts/rag_search.py Index.search returns these fields; citation_gate checks immutable fields against corpus.
- scripts/tutor_context.py _assemble validates candidates before projection. _copy_chunk explicitly copies a smaller field set, excluding all three rights fields and source_fields.
- knowledge/tutor/context-pack.schema.json $defs.chunk uses additionalProperties:false and does not define those fields. Simply adding fields to projection without updating the schema would fail validation.
- scripts/brain.py grounded_decision flattens the projected chunks into references and also returns lesson_context. Both outputs therefore omit the rights metadata. access=public and source_access_verified=False remain, but neither substitutes for the explicit no-redistribution policy.
- scripts/test_rag.py test_provenance covers tampering at raw hit level. scripts/test_tutor_context.py tests grouping, hints, privacy and no-match but not preservation of rights metadata at handoff. Existing S13 rights-hardening report describes raw retrieval, not this projection.

## Minimal diagnostic (proposed, not executed)
From repository root, with existing dependencies installed:
```python
# PYTHONPATH=scripts python (or run from scripts/)
from rag_search import Index
from brain import grounded_decision
raw = Index().search("G02", topic="G02")
out = grounded_decision({"intent":"explain","objective":"G02"})
fields = {"rights_status","indexing_basis","redistribution_allowed","source_fields"}
assert raw and all(fields <= set(h) for h in raw)
assert out["references"]
assert all(fields <= set(h) for h in out["references"])
```
Static expectation: last assertion fails. No Python execution performed; no measured retrieval scores. Exact revision regression run https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49322909409 completed successfully; no exact-SHA semantic run returned. Historical benchmark and independent intake reviewed; no sealed set accessed. No open PRs at initial inspection. Topic crowding already documented separately; this review targets a distinct contract defect.

## Engineering handoff
Within S13 provenance integration scope, preserve the three rights fields and exact source_fields in the reference projection and schema (version contract if required). Add tests on both explanation and correction packs, asserting exact equality to validated raw evidence by ID and explicit false redistribution flag. Keep citation gate before projection; do not claim schema validation authenticates externally modified packs. Preserve lexical default, corpus and no-network behavior. No core patch proposed here; no S14–S18 advancement. This helps tutors distinguish public visibility from permission to redistribute source material in study handouts. It does not establish claim entailment, German accuracy or TestDaF effectiveness.

Independent reviewers, sealed evaluation and owner-approved promotion criteria remain missing. MAK read-only preflight at 3d9eee032b9b048632c9a8c9266aa862b405812b: AGENTS.md, README.md, standards/academic-quality.md, standards/source-integrity.md, skills/design-learning/SKILL.md. Plain technical Markdown, no visual production or render claim; R8 unchanged.
