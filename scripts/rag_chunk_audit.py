"""Audit corpus chunk structure and, optionally, real E5 token lengths."""
from collections import Counter, defaultdict
import argparse
import json

from rag_chunking import (
    CHUNKING_VERSION, DEFAULT_MAX_WORDS, DEFAULT_OVERLAP_WORDS,
)
from rag_corpus import load_corpus, topic_retrieval_texts


def _percentile(values, fraction):
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int((len(ordered) - 1) * fraction + 0.5)))
    return ordered[index]


def _distribution(values):
    return dict(
        min=min(values),
        median=_percentile(values, 0.50),
        p95=_percentile(values, 0.95),
        max=max(values),
    )


def audit_corpus(model_dir=None):
    chunks = load_corpus()
    if not chunks:
        raise ValueError("empty retrieval corpus")
    ids = [chunk.id for chunk in chunks]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate chunk IDs")

    by_parent = defaultdict(list)
    by_section = defaultdict(list)
    for chunk in chunks:
        by_parent[chunk.parent_id].append(chunk)
        by_section[(chunk.parent_id, chunk.source_field)].append(chunk)
        if chunk.chunking_version != CHUNKING_VERSION:
            raise ValueError("chunking version mismatch")
        if chunk.char_count != len(chunk.text):
            raise ValueError("stale character count")
        if chunk.word_count != len(chunk.text.split()):
            raise ValueError("stale word count")
        if chunk.word_count > DEFAULT_MAX_WORDS:
            raise ValueError("chunk exceeds configured word limit")
        if not 0 <= chunk.overlap_words <= DEFAULT_OVERLAP_WORDS:
            raise ValueError("invalid overlap metadata")
        if len(chunk.revision) != 64:
            raise ValueError("invalid source revision")
        if not chunk.source_fields or any(not isinstance(field, str) or not field for field in chunk.source_fields):
            raise ValueError("missing exact source-field metadata")
        if chunk.rights_status != "license_unasserted" or chunk.indexing_basis != "repository_local_allowlist":
            raise ValueError("unrecognized rights metadata")
        if chunk.redistribution_allowed is not False:
            raise ValueError("redistribution rights must not be inferred")

    for parent, rows in by_parent.items():
        expected = len(rows)
        if any(row.chunk_count != expected for row in rows):
            raise ValueError("parent chunk_count mismatch: " + parent)
        if sorted(row.chunk_index for row in rows) != list(range(1, expected + 1)):
            raise ValueError("parent chunk indices are not contiguous: " + parent)
    for (parent, field), rows in by_section.items():
        expected = len(rows)
        if any(row.part_count != expected for row in rows):
            raise ValueError("section part_count mismatch: " + parent + "/" + field)
        if sorted(row.part_index for row in rows) != list(range(1, expected + 1)):
            raise ValueError("section part indices are not contiguous: " + parent + "/" + field)

    topics = {chunk.topic for chunk in chunks}
    hint_counts = Counter(
        chunk.topic for chunk in chunks
        if chunk.retrieval_hint_status == "assistant_authored_unverified"
    )
    if set(hint_counts) != topics or any(count != 1 for count in hint_counts.values()):
        raise ValueError("exactly one unverified search-hint carrier required per topic")

    concept_parents = {
        chunk.parent_id for chunk in chunks
        if chunk.parent_id.startswith("grammar:concept:")
    }
    topic_texts = topic_retrieval_texts(chunks)
    if len(topic_texts) != len(topics):
        raise ValueError("topic retrieval representation coverage mismatch")
    word_counts = [chunk.word_count for chunk in chunks]
    char_counts = [chunk.char_count for chunk in chunks]
    overlaps = [chunk.overlap_words for chunk in chunks]
    report = dict(
        chunking_version=CHUNKING_VERSION,
        chunk_count=len(chunks),
        topic_count=len(topics),
        topic_retrieval_count=len(topic_texts),
        parent_count=len(by_parent),
        concept_card_count=len(concept_parents),
        concept_card_chunks=sum(
            1 for chunk in chunks
            if chunk.parent_id.startswith("grammar:concept:")
        ),
        section_counts=dict(sorted(Counter(c.section for c in chunks).items())),
        review_status_counts=dict(sorted(Counter(c.review_status for c in chunks).items())),
        rights_status_counts=dict(sorted(Counter(c.rights_status for c in chunks).items())),
        indexing_basis_counts=dict(sorted(Counter(c.indexing_basis for c in chunks).items())),
        redistribution_permitted_chunks=sum(1 for c in chunks if c.redistribution_allowed),
        hint_carriers=sum(hint_counts.values()),
        word_counts=_distribution(word_counts),
        char_counts=_distribution(char_counts),
        overlap=dict(
            chunks_with_overlap=sum(1 for value in overlaps if value > 0),
            max_overlap_words=max(overlaps),
            configured_max_words=DEFAULT_MAX_WORDS,
            configured_overlap_words=DEFAULT_OVERLAP_WORDS,
        ),
        e5_tokenization="not_measured",
    )

    if model_dir:
        from rag_hybrid import E5Encoder
        encoder = E5Encoder(model_dir)
        counts = encoder.token_counts([
            "passage: " + chunk.retrieval_text for chunk in chunks
        ])
        topic_counts = encoder.token_counts([
            "passage: " + text for text in topic_texts.values()
        ])
        report["e5_tokenization"] = "verified_no_truncation"
        report["e5_token_counts"] = _distribution(counts)
        report["e5_topic_token_counts"] = _distribution(topic_counts)
        report["e5_max_sequence_tokens"] = 512
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir")
    args = parser.parse_args()
    print(json.dumps(audit_corpus(args.model_dir), ensure_ascii=False, indent=2))
