# Retrieval corpus — scope, provenance and review

Status: S13 prototype. Search hints are assistant-authored and require German-language review. The corpus is not an authoritative grammar reference, a complete B2–C1 lexicon, or a production RAG knowledge base.

## Separation of retrieval and evidence

- `knowledge/grammar/taxonomy.json`: allowlisted fields are title, rule, example and error category. Prompt and answer fields are deliberately excluded.
- `knowledge/vocabulary/modules.json`: allowlisted fields are title, example and practice. Learner records and private content are excluded.
- `topic-enrichment.json`: multilingual German/English query phrases for all 33 current topics. These are discovery hints, not definitions, cited source passages or answer keys.
- `knowledge/grammar/concept-cards.json`: 12 original grammar explanations with examples, distinctions, common errors and IDS grammis source URLs. These cards are indexed as separate chunks, but remain `needs_human_review` until a qualified reviewer checks the content. They are not yet production teaching material.
- The current index contains 45 chunks: 33 base grammar/vocabulary topics plus 12 source-linked grammar concept cards. The corpus loader creates `retrieval_text` for BM25 and E5 indexing. Search results intentionally omit this field. Tutors receive the source text, stable ID, locator, revision and review metadata instead.
- Every chunk records exact `source_fields` in addition to its stable parent/document ID, section and part coordinates, counts, overlap, language, access, origin, review status, source references, locator, revision hash and chunking version.
- `rights_status=license_unasserted` and `redistribution_allowed=false` are explicit: repository visibility and local indexing do not grant redistribution rights or assert a third-party license. `indexing_basis=repository_local_allowlist` records why this corpus entry was admitted.
- Concept-card source links are parsed and restricted to the exact HTTPS host `grammis.ids-mannheim.de`; prefix-lookalike domains and credential-bearing URLs fail closed. Hint and card schemas reject unknown fields so hidden instructions cannot enter the indexed metadata.
- Every chunk records the relevant source files and hashes them in its revision. A changed source invalidates the prior revision.
- Citation validation checks exact corpus membership and provenance. It does not prove that a passage semantically supports a proposed answer.

## Rights and privacy boundary

Do not index copyrighted textbook passages, answer keys, private learner work, account data, personal records or unverified access-controlled material. Chapter mappings may guide authorized study but do not grant rights to reproduce or index a book. Public reference metadata and private learner evidence must remain separate. `access=public` describes repository visibility only; it is not a license grant.

## Adding or revising search hints

1. Use an existing topic ID from the grammar taxonomy or vocabulary modules; do not create an alias-only topic.
2. Add concise, plausible learner formulations to both `de` and `en` arrays. These are query paraphrases, not translations that must be word-for-word equivalent.
3. Avoid unsupported linguistic claims, answer fragments, private learner wording and textbook quotations.
4. Keep each phrase non-empty and at most 180 characters. Duplicate phrases within a language list are rejected.
5. Keep the document-level authorship and review status accurate. Do not mark the hints verified until a qualified reviewer has checked them.
6. Run `python -m unittest discover -s scripts -v`, `python scripts/validate_repository.py`, and the offline semantic workflow.

## Promotion gates

Before treating a topic as fully reviewed teaching evidence, have a qualified reviewer verify the explanatory source and add or verify:
- precise rule or lexical sense and grammatical properties;
- examples and counterexamples in original German;
- relevant distinctions from nearby concepts;
- learner-facing transfer tasks, with answer keys stored separately;
- stable primary-source references and edition/section locators;
- explicit linguistic review status.

A high retrieval score is not a correctness score. A passing benchmark is not proof of teaching efficacy. Current benchmark judgments are assistant-authored, small and provisional; independent expert review and learner validation remain open.
