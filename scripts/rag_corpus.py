"""Allowlisted original repository knowledge with section-aware provenance.

Only explicit fields are indexed. Prompts, solutions, learner records, textbook
pages and private material are excluded. Search hints never become evidence.
"""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit

from rag_chunking import CHUNKING_VERSION, split_section


@dataclass(frozen=True)
class Chunk:
    id: str
    parent_id: str
    document: str
    source_field: str
    source_fields: tuple
    section: str
    section_label: str
    locator: str
    revision: str
    title: str
    text: str
    topic: str
    domain: str
    retrieval_text: str
    chunk_index: int
    chunk_count: int
    section_index: int
    section_count: int
    part_index: int
    part_count: int
    char_count: int
    word_count: int
    overlap_words: int
    chunking_version: str
    supplemental_documents: tuple = ()
    source_refs: tuple = ()
    retrieval_hint_status: str = "not_applied"
    language: str = "de"
    access: str = "public"
    rights_status: str = "license_unasserted"
    indexing_basis: str = "repository_local_allowlist"
    redistribution_allowed: bool = False
    origin: str = "repository_original"
    review_status: str = "prototype"


def _normal(raw):
    return raw.replace(b"\r\n", b"\n")


def _revision(sources):
    digest = sha256()
    digest.update(b"chunking-version\0")
    digest.update(CHUNKING_VERSION.encode("utf-8"))
    digest.update(b"\0")
    for path, raw in sorted(sources):
        digest.update(path.encode("utf-8"))
        digest.update(b"\0")
        digest.update(_normal(raw))
        digest.update(b"\0")
    return digest.hexdigest()


def _read(root, path):
    raw = (root / path).read_bytes()
    return raw, json.loads(raw)


def _validate_hints(data, expected):
    if not isinstance(data, dict):
        raise ValueError("retrieval hint document")
    if (set(data) != {"schema_version", "authorship", "review_status", "usage", "topics"}
            or data.get("schema_version") != 1
            or data.get("authorship") != "assistant_authored"):
        raise ValueError("retrieval hint metadata")
    if data.get("review_status") != "needs_human_review":
        raise ValueError("retrieval hint review status")
    rows = data.get("topics")
    if not isinstance(rows, list):
        raise ValueError("retrieval topics")
    by_id = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("retrieval topic object")
        if set(row) != {"id", "de", "en"}:
            raise ValueError("unexpected retrieval hint fields")
        ident = row.get("id")
        if not isinstance(ident, str) or ident in by_id:
            raise ValueError("duplicate or invalid retrieval topic")
        for field in ("de", "en"):
            values = row.get(field)
            if not isinstance(values, list) or not values:
                raise ValueError("retrieval phrases")
            if any(not isinstance(v, str) or not v.strip() or len(v) > 180 for v in values):
                raise ValueError("invalid retrieval phrase")
            if len({v.casefold() for v in values}) != len(values):
                raise ValueError("duplicate retrieval phrase")
        by_id[ident] = row
    if set(by_id) != set(expected):
        raise ValueError("retrieval topic coverage mismatch")
    return by_id


def _validate_cards(data, grammar_topics):
    if (not isinstance(data, dict)
            or set(data) != {"schema_version", "authorship", "review_status", "target_band", "source_policy", "cards"}
            or data.get("schema_version") != 1):
        raise ValueError("concept card document")
    if (data.get("authorship") != "assistant_authored"
            or data.get("review_status") != "needs_human_review"):
        raise ValueError("concept card review metadata")
    cards = data.get("cards")
    if not isinstance(cards, list):
        raise ValueError("concept cards")
    result = {}
    for card in cards:
        if not isinstance(card, dict):
            raise ValueError("concept card object")
        if set(card) != {"id", "topic", "title", "explanation", "distinction", "examples", "common_errors", "source_refs"}:
            raise ValueError("unexpected concept card fields")
        ident = card.get("id")
        topic = card.get("topic")
        if (not isinstance(ident, str) or ident in result
                or not isinstance(topic, str) or topic not in grammar_topics
                or ident != "grammar:concept:" + topic):
            raise ValueError("concept card identity")
        for field in ("title", "explanation", "distinction"):
            if not isinstance(card.get(field), str) or not card[field].strip():
                raise ValueError("concept card text")
        for field in ("examples", "common_errors", "source_refs"):
            values = card.get(field)
            if not isinstance(values, list) or not values:
                raise ValueError("concept card supporting fields")
            if any(not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError("concept card supporting text")
        if len(card["examples"]) < 2 or len(card["common_errors"]) < 1:
            raise ValueError("concept card pedagogical depth")
        for source_url in card["source_refs"]:
            parsed = urlsplit(source_url)
            if (parsed.scheme != "https" or parsed.hostname != "grammis.ids-mannheim.de"
                    or parsed.username is not None or parsed.password is not None
                    or parsed.port not in (None, 443)):
                raise ValueError("concept card source allowlist")
        if any(k in card for k in ("prompt", "answer", "solution", "answer_key")):
            raise ValueError("exercise material is not indexable")
        result[ident] = card
    if len(result) != len({c["topic"] for c in cards}):
        raise ValueError("duplicate concept topic")
    return result


def _hint_text(hint):
    return list(hint["de"]) + list(hint["en"])


def load_corpus():
    root = Path(__file__).resolve().parents[1]
    result = []
    seen = set()
    hints_path = "knowledge/retrieval/topic-enrichment.json"
    cards_path = "knowledge/grammar/concept-cards.json"
    grammar_path = "knowledge/grammar/taxonomy.json"
    hints_raw, hints_data = _read(root, hints_path)
    cards_raw, cards_data = _read(root, cards_path)
    sources = (
        ("grammar", grammar_path, ("rule", "example")),
        ("vocabulary", "knowledge/vocabulary/modules.json", ("example", "practice")),
    )
    loaded = []
    all_topics = []
    grammar_topics = set()
    for domain, path, fields in sources:
        raw, rows = _read(root, path)
        prefix = "G" if domain == "grammar" else "V"
        topics = []
        for row in rows:
            topic = row.get("id")
            if (not isinstance(topic, str) or len(topic) != 3 or topic[0] != prefix
                    or not topic[1:].isascii() or not topic[1:].isdigit()):
                raise ValueError("invalid topic")
            topics.append(topic)
        if domain == "grammar":
            grammar_topics = set(topics)
        loaded.append((domain, path, fields, raw, rows))
        all_topics.extend(topics)
    if len(all_topics) != len(set(all_topics)):
        raise ValueError("duplicate source topic")

    hint_map = _validate_hints(hints_data, all_topics)
    cards = _validate_cards(cards_data, grammar_topics)
    card_topics = {card["topic"] for card in cards.values()}
    grammar_raw = next(raw for domain, path, fields, raw, rows in loaded if domain == "grammar")

    # Short topic records are atomic. For topics with a concept card, the card's
    # explanation chunk is the single carrier of multilingual search hints.
    for domain, path, fields, raw, rows in loaded:
        for row in rows:
            topic = row["id"]
            ident = domain + ":" + topic
            values = [row["title"]] + [row[f] for f in fields]
            if not all(isinstance(v, str) and v.strip() for v in values):
                raise ValueError("empty knowledge field")
            if domain == "grammar":
                error = row.get("error")
                if not isinstance(error, str) or not error.strip():
                    raise ValueError("missing grammar error category")
                values.append("Fehlerkategorie: " + error)
            text = "\n".join(values[1:])
            has_hints = domain == "vocabulary" or topic not in card_topics
            hint = hint_map[topic]
            revision_sources = [(path, raw)]
            if has_hints:
                revision_sources.append((hints_path, hints_raw))
            retrieval_parts = [topic, values[0], "Kernwissen", text]
            if has_hints:
                retrieval_parts.extend(_hint_text(hint))
            if ident in seen:
                raise ValueError("duplicate chunk")
            seen.add(ident)
            result.append(Chunk(
                id=ident, parent_id=ident, document=path,
                source_field="topic_record",
                source_fields=tuple(fields + (("error",) if domain == "grammar" else ())),
                section="core", section_label="Kernwissen",
                locator="id=" + topic + ";fields=" + ",".join(fields + (("error",) if domain == "grammar" else ())),
                revision=_revision(revision_sources), title=values[0], text=text,
                topic=topic, domain=domain, retrieval_text="\n".join(retrieval_parts),
                chunk_index=1, chunk_count=1, section_index=1, section_count=1,
                part_index=1, part_count=1, char_count=len(text),
                word_count=len(text.split()), overlap_words=0,
                chunking_version=CHUNKING_VERSION,
                supplemental_documents=(hints_path,) if has_hints else (),
                source_refs=(),
                retrieval_hint_status="assistant_authored_unverified" if has_hints else "not_applied",
                language="de", access="public", origin="repository_original",
                review_status="prototype",
            ))

    # Longer concept cards are split by pedagogical field, not by arbitrary
    # character windows. The explanation keeps the legacy parent ID.
    section_specs = (
        ("explanation", "Erklärung"),
        ("distinction", "Unterscheidung"),
        ("examples", "Beispiele"),
        ("common_errors", "Typische Fehler"),
    )
    for ident, card in cards.items():
        topic = card["topic"]
        hint = hint_map[topic]
        section_parts = []
        for section_index, (field, label) in enumerate(section_specs, 1):
            value = card[field]
            section_text = "\n".join(value) if isinstance(value, list) else value
            segments = split_section(section_text)
            for segment in segments:
                if field == "explanation":
                    suffix = "" if segment.part_index == 1 else f":part-{segment.part_index:03d}"
                else:
                    slug = {
                        "distinction": "distinction",
                        "examples": "examples",
                        "common_errors": "common-errors",
                    }[field]
                    suffix = ":" + slug
                    if segment.part_index > 1:
                        suffix += f":part-{segment.part_index:03d}"
                chunk_id = ident + suffix
                has_hints = field == "explanation"
                retrieval_parts = [topic, card["title"], label, segment.text]
                if has_hints:
                    retrieval_parts.extend(_hint_text(hint))
                revision_sources = [
                    (cards_path, cards_raw),
                    (grammar_path, grammar_raw),
                ]
                if has_hints:
                    revision_sources.append((hints_path, hints_raw))
                section_parts.append(dict(
                    id=chunk_id, field=field, label=label,
                    section_index=section_index, part_index=segment.part_index,
                    part_count=segment.part_count, segment=segment,
                    has_hints=has_hints, retrieval_text="\n".join(retrieval_parts),
                    revision=_revision(revision_sources),
                ))

        chunk_count = len(section_parts)
        for chunk_index, part in enumerate(section_parts, 1):
            segment = part["segment"]
            chunk_id = part["id"]
            if chunk_id in seen:
                raise ValueError("duplicate chunk")
            seen.add(chunk_id)
            field = part["field"]
            has_hints = part["has_hints"]
            supplemental = (grammar_path, hints_path) if has_hints else (grammar_path,)
            result.append(Chunk(
                id=chunk_id, parent_id=ident, document=cards_path,
                source_field=field, source_fields=(field,),
                section=field, section_label=part["label"],
                locator=f"id={ident};field={field};part={segment.part_index}/{segment.part_count}",
                revision=part["revision"], title=card["title"], text=segment.text,
                topic=topic, domain="grammar", retrieval_text=part["retrieval_text"],
                chunk_index=chunk_index, chunk_count=chunk_count,
                section_index=part["section_index"], section_count=len(section_specs),
                part_index=segment.part_index, part_count=segment.part_count,
                char_count=segment.char_count, word_count=segment.word_count,
                overlap_words=segment.overlap_words, chunking_version=CHUNKING_VERSION,
                supplemental_documents=supplemental,
                source_refs=tuple(card["source_refs"]),
                retrieval_hint_status="assistant_authored_unverified" if has_hints else "not_applied",
                language="de", access="public", origin="assistant_authored",
                review_status="needs_human_review",
            ))

    if len(seen) != len(result):
        raise ValueError("duplicate corpus chunk identity")
    if {chunk.topic for chunk in result} != set(all_topics):
        raise ValueError("corpus topic coverage mismatch")
    hint_carriers = Counter(c.topic for c in result
                            if c.retrieval_hint_status == "assistant_authored_unverified")
    if set(hint_carriers) != set(all_topics) or any(v != 1 for v in hint_carriers.values()):
        raise ValueError("exactly one search-hint carrier required per topic")
    return tuple(result)



def topic_retrieval_texts(chunks=None):
    """Build one complete retrieval representation per topic, without merging evidence."""
    from collections import defaultdict
    rows = tuple(load_corpus() if chunks is None else chunks)
    grouped = defaultdict(list)
    for chunk in rows:
        grouped[chunk.topic].append(chunk)
    result = {}
    for topic, topic_chunks in grouped.items():
        base = next((c for c in topic_chunks if c.source_field == "topic_record"), None)
        if base is None:
            raise ValueError("topic has no atomic source record: " + topic)
        parts = [base.retrieval_text]
        card_chunks = sorted(
            (c for c in topic_chunks if c.source_field != "topic_record"),
            key=lambda c: (c.section_index, c.part_index, c.id),
        )
        for chunk in card_chunks:
            if chunk.source_field == "explanation" and chunk.part_index == 1:
                parts.append(chunk.retrieval_text)
            else:
                parts.append(chunk.section_label + ": " + chunk.text)
        result[topic] = "\n".join(parts)
    return dict(sorted(result.items()))
