"""Section-aware, provenance-preserving chunk primitives for S13.

Short/atomic records remain intact. Only an over-limit section is split, with
overlap confined to that section. This module does not load or authorize sources.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import re
from typing import Iterable

CHUNKING_VERSION = "s13-section-v1"
MAX_WORDS = 180
OVERLAP_WORDS = 24
E5_MAX_TOKENS = 512


@dataclass(frozen=True)
class Section:
    name: str
    source_field: str
    text: str
    atomic: bool = False


@dataclass(frozen=True)
class ChunkRecord:
    id: str
    parent_id: str
    source_field: str
    section: str
    section_index: int
    section_count: int
    part_index: int
    part_count: int
    text: str
    character_count: int
    word_count: int
    overlap_words: int
    language: str
    access: str
    rights: str
    origin: str
    review_status: str
    source_refs: tuple[str, ...]
    locator: str
    revision_hash: str
    chunking_version: str
    retrieval_text: str
    hint_status: str | None = None


def _word_spans(text: str):
    return list(re.finditer(r"\S+", text))


def _parts(text: str, *, atomic: bool, max_words: int, overlap_words: int):
    spans = _word_spans(text)
    count = len(spans)
    if count <= max_words:
        return [(text, 0)]
    if atomic:
        raise ValueError("atomic section exceeds maximum; it must be reviewed, not split")
    if not 0 <= overlap_words < max_words:
        raise ValueError("overlap must be smaller than maximum")
    result = []
    start = 0
    previous_end = 0
    while start < count:
        end = min(start + max_words, count)
        left = spans[start].start()
        right = spans[end - 1].end()
        overlap = max(0, previous_end - start)
        result.append((text[left:right], overlap))
        if end == count:
            break
        previous_end = end
        start = end - overlap_words
    return result


def chunk_document(*, parent_id: str, title: str, topic: str,
                   sections: Iterable[Section], language: str,
                   access: str, rights: str, origin: str,
                   review_status: str, source_refs: Iterable[str],
                   locator: str, revision_hash: str,
                   hints: Iterable[str] = (), max_words: int = MAX_WORDS,
                   overlap_words: int = OVERLAP_WORDS):
    """Create deterministic chunks; hints are attached to the first chunk only."""
    required = (parent_id, title, topic, language, access, rights, origin,
                review_status, locator, revision_hash)
    if any(not isinstance(v, str) or not v.strip() for v in required):
        raise ValueError("required provenance field missing")
    if not re.fullmatch(r"[0-9a-f]{64}", revision_hash):
        raise ValueError("revision_hash must be a SHA-256 hex digest")
    if not 1 <= max_words <= MAX_WORDS:
        raise ValueError("max_words must be between 1 and 180")
    if not 0 <= overlap_words < max_words:
        raise ValueError("invalid overlap")
    refs = tuple(source_refs)
    hint_values = tuple(hints)
    if any(not isinstance(x, str) or not x.strip() for x in refs + hint_values):
        raise ValueError("source references and hints must be non-empty strings")
    section_rows = tuple(sections)
    if not section_rows:
        raise ValueError("at least one section is required")
    if any(not isinstance(s, Section) for s in section_rows):
        raise ValueError("sections must be Section records")
    if len({s.name for s in section_rows}) != len(section_rows):
        raise ValueError("section names must be unique")
    expanded = []
    for section_index, section in enumerate(section_rows, 1):
        if not section.name or not section.source_field:
            raise ValueError("invalid section metadata")
        if not isinstance(section.text, str) or not section.text.strip():
            raise ValueError("empty section")
        pieces = _parts(section.text, atomic=section.atomic,
                        max_words=max_words, overlap_words=overlap_words)
        for part_index, (body, overlap) in enumerate(pieces, 1):
            expanded.append((section, section_index, part_index, len(pieces), body, overlap))
    result = []
    for index, (section, section_index, part_index, part_count, body, overlap) in enumerate(expanded):
        is_primary = index == 0
        retrieval_text = "\n".join(
            [topic, title, section.name, body] +
            (list(hint_values) if is_primary else [])
        )
        identity = {
            "parent_id": parent_id, "source_field": section.source_field,
            "section": section.name, "section_index": section_index,
            "part_index": part_index, "body": body,
            "revision_hash": revision_hash, "chunking_version": CHUNKING_VERSION,
        }
        digest = sha256(json.dumps(identity, ensure_ascii=False, sort_keys=True,
                                   separators=(",", ":")).encode("utf-8")).hexdigest()
        ident = parent_id + ":" + section.name + ":" + str(part_index) + ":" + digest[:16]
        result.append(ChunkRecord(
            id=ident, parent_id=parent_id, source_field=section.source_field,
            section=section.name, section_index=section_index,
            section_count=len(section_rows), part_index=part_index,
            part_count=part_count, text=body, character_count=len(body),
            word_count=len(_word_spans(body)), overlap_words=overlap,
            language=language, access=access, rights=rights, origin=origin,
            review_status=review_status, source_refs=refs, locator=locator,
            revision_hash=revision_hash, chunking_version=CHUNKING_VERSION,
            retrieval_text=retrieval_text,
            hint_status="assistant_authored_unverified" if is_primary and hint_values else None,
        ))
    return tuple(result)


def validate_e5_input(tokenizer, text: str, *, prefix: str = "passage: ",
                      max_tokens: int = E5_MAX_TOKENS) -> int:
    """Count real tokenizer IDs including prefix and special tokens; never truncate."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("E5 input must be non-empty")
    encoded = tokenizer(prefix + text, add_special_tokens=True,
                        truncation=False, padding=False)
    ids = encoded["input_ids"]
    if ids and isinstance(ids[0], list):
        if len(ids) != 1:
            raise ValueError("expected one E5 input")
        ids = ids[0]
    count = len(ids)
    if count > max_tokens:
        raise ValueError(f"E5 input has {count} tokens; limit is {max_tokens}")
    return count


def encode_in_batches(encoder, texts, *, tokenizer, batch_size=16,
                      prefix="passage: ", max_tokens=E5_MAX_TOKENS):
    """Validate all complete inputs before bounded local inference batches."""
    if type(batch_size) is not int or not 1 <= batch_size <= 64:
        raise ValueError("batch_size must be 1..64")
    rows = list(texts)
    for text in rows:
        validate_e5_input(tokenizer, text, prefix=prefix, max_tokens=max_tokens)
    vectors = []
    for start in range(0, len(rows), batch_size):
        batch = [prefix + text for text in rows[start:start + batch_size]]
        encoded = encoder.encode(batch)
        if len(encoded) != len(batch):
            raise ValueError("encoder returned an unexpected batch size")
        vectors.extend(encoded)
    return vectors


def chunk_report(chunks):
    """Return a JSON-serializable audit summary without source text or hints."""
    rows = list(chunks)
    return {
        "chunking_version": CHUNKING_VERSION,
        "max_words": MAX_WORDS,
        "overlap_words": OVERLAP_WORDS,
        "chunk_count": len(rows),
        "parent_count": len({c.parent_id for c in rows}),
        "over_limit_chunks": [c.id for c in rows if c.word_count > MAX_WORDS],
        "missing_provenance": [c.id for c in rows if not all(
            (c.parent_id, c.source_field, c.section, c.revision_hash,
             c.locator, c.rights, c.access, c.origin, c.review_status)
        )],
        "hinted_chunk_ids": [c.id for c in rows if c.hint_status],
        "records": [{
            "id": c.id, "parent_id": c.parent_id, "source_field": c.source_field,
            "section": c.section, "section_index": c.section_index,
            "section_count": c.section_count, "part_index": c.part_index,
            "part_count": c.part_count, "character_count": c.character_count,
            "word_count": c.word_count, "overlap_words": c.overlap_words,
            "language": c.language, "access": c.access, "rights": c.rights,
            "origin": c.origin, "review_status": c.review_status,
            "source_refs": list(c.source_refs), "locator": c.locator,
            "revision_hash": c.revision_hash, "chunking_version": c.chunking_version,
            "hint_status": c.hint_status,
        } for c in rows],
    }
