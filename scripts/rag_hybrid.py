"""Offline multilingual-E5 retrieval with parent-level ranking and section evidence."""
from pathlib import Path
from dataclasses import asdict
from math import isfinite

from rag_corpus import topic_retrieval_texts
from rag_search import Index, tokens, citation_gate

MAX_SEQUENCE_TOKENS = 512
ENCODE_BATCH_SIZE = 32


def validate_e5_prefixes(texts):
    """Require the documented E5 task prefix before any tokenizer/model call."""
    if not isinstance(texts, (list, tuple)) or not texts:
        raise ValueError("non-empty text sequence required")
    if any(not isinstance(text, str)
           or not any(text.startswith(prefix) and text[len(prefix):].strip()
                      for prefix in ("query: ", "passage: "))
           for text in texts):
        raise ValueError("E5 inputs must include a non-empty query: or passage: prefix")
    return texts


def token_lengths(tokenizer, texts, *, max_tokens=MAX_SEQUENCE_TOKENS):
    if not isinstance(texts, (list, tuple)) or not texts:
        raise ValueError("non-empty text sequence required")
    if type(max_tokens) is not int or max_tokens < 1:
        raise ValueError("max_tokens")
    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("non-empty strings required")
    encoded = tokenizer(list(texts), add_special_tokens=True,
                        truncation=False, padding=False)
    input_ids = encoded.get("input_ids")
    if not isinstance(input_ids, (list, tuple)) or len(input_ids) != len(texts):
        raise ValueError("tokenizer returned an invalid batch")
    lengths = [len(row) for row in input_ids]
    if any(length > max_tokens for length in lengths):
        index = max(range(len(lengths)), key=lambda i: lengths[i])
        raise ValueError(
            f"input {index} has {lengths[index]} tokens; maximum is {max_tokens}; "
            "split the source section before embedding"
        )
    return lengths


class E5Encoder:
    def __init__(self, model_dir):
        path = Path(model_dir)
        if not path.is_dir():
            raise FileNotFoundError("local E5 model directory required")
        import torch
        from transformers import AutoModel, AutoTokenizer
        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(
            str(path.resolve()), local_files_only=True, trust_remote_code=False)
        self.model = AutoModel.from_pretrained(
            str(path.resolve()), local_files_only=True,
            trust_remote_code=False, use_safetensors=True).to("cpu").eval()
        if self.model.config.hidden_size != 384:
            raise ValueError("expected 384-dimensional E5-small model")

    def token_counts(self, texts):
        validate_e5_prefixes(texts)
        return token_lengths(self.tokenizer, texts)

    def encode(self, texts):
        if not isinstance(texts, (list, tuple)) or not texts:
            raise ValueError("non-empty text sequence required")
        validate_e5_prefixes(texts)
        torch = self.torch
        vectors = []
        with torch.inference_mode():
            for offset in range(0, len(texts), ENCODE_BATCH_SIZE):
                batch_texts = list(texts[offset:offset + ENCODE_BATCH_SIZE])
                token_lengths(self.tokenizer, batch_texts)
                batch = self.tokenizer(
                    batch_texts, max_length=MAX_SEQUENCE_TOKENS,
                    padding=True, truncation=False, return_tensors="pt")
                if batch["input_ids"].shape[1] > MAX_SEQUENCE_TOKENS:
                    raise ValueError("padded E5 batch exceeds the 512-token limit")
                hidden = self.model(**batch).last_hidden_state
                mask = batch["attention_mask"].unsqueeze(-1)
                pooled = (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1)
                vectors.extend(torch.nn.functional.normalize(
                    pooled, p=2, dim=1).tolist())
        return vectors


def _vectors(rows, n):
    if len(rows) != n:
        raise ValueError("embedding count")
    for row in rows:
        if len(row) != 384 or not all(isfinite(x) for x in row) or abs(sum(x*x for x in row)-1) > 0.001:
            raise ValueError("invalid normalized vector")
    return rows


def _cosine(left, right):
    return sum(a * b for a, b in zip(left, right))


class HybridIndex:
    def __init__(self, encoder):
        self.encoder = encoder
        self.lexical = Index()
        self.chunks = self.lexical.chunks
        self.groups = self.lexical.topic_groups
        self.chunk_vectors = _vectors(
            encoder.encode(["passage: " + c.retrieval_text for c in self.chunks]),
            len(self.chunks))
        self.chunk_vector_by_id = {
            chunk.id: vector for chunk, vector in zip(self.chunks, self.chunk_vectors)
        }
        self.topic_texts = topic_retrieval_texts(self.chunks)
        self.topics = list(self.topic_texts)
        self.topic_vectors = _vectors(
            encoder.encode(["passage: " + self.topic_texts[t] for t in self.topics]),
            len(self.topics))

    def search(self, query, *, k=5, domain=None, topic=None,
               method="hybrid", min_cosine=0.8):
        """Return at most one best evidence section per ranked topic."""
        if method not in ("bm25", "semantic", "hybrid"):
            raise ValueError("method")
        if type(k) is not int or not 1 <= k <= 20:
            raise ValueError("k")
        if type(min_cosine) not in (int, float) or not isfinite(min_cosine) or not -1 <= min_cosine <= 1:
            raise ValueError("cosine threshold")
        if method == "bm25":
            return self.lexical.search_topics(query, k=k, domain=domain, topic=topic)
        if not tokens(query):
            return []
        q = _vectors(self.encoder.encode(["query: " + query]), 1)[0]
        dense = []
        for ident, vector in zip(self.topics, self.topic_vectors):
            group = self.groups[ident]
            if (domain and group[0].domain != domain) or (topic and ident != topic):
                continue
            cosine = _cosine(q, vector)
            if cosine < min_cosine:
                continue
            best = max(group, key=lambda c: _cosine(q, self.chunk_vector_by_id[c.id]))
            hit = asdict(best)
            hit.pop("retrieval_text")
            hit.update(score=cosine, method="semantic", cosine=cosine,
                       evidence_role="reference_data_only")
            dense.append(hit)
        dense.sort(key=lambda h: (-h["score"], h["topic"], h["id"]))
        if method == "semantic":
            return dense[:k]
        lexical = self.lexical.search_topics(query, k=20, domain=domain, topic=topic)
        return fuse(lexical, dense[:20], k=k)

    def search_chunks(self, query, *, k=20, domain=None, topic=None,
                      method="hybrid", min_cosine=0.8):
        """Return raw chunk rankings for diagnostics, not topic-level decisions."""
        if method not in ("bm25", "semantic", "hybrid"):
            raise ValueError("method")
        if type(k) is not int or not 1 <= k <= 20:
            raise ValueError("k")
        if type(min_cosine) not in (int, float) or not isfinite(min_cosine) or not -1 <= min_cosine <= 1:
            raise ValueError("cosine threshold")
        lexical = self.lexical.search(query, k=20, domain=domain, topic=topic)
        if method == "bm25":
            return lexical[:k]
        if not tokens(query):
            return []
        q = _vectors(self.encoder.encode(["query: " + query]), 1)[0]
        dense = []
        for chunk, vector in zip(self.chunks, self.chunk_vectors):
            if (domain and chunk.domain != domain) or (topic and chunk.topic != topic):
                continue
            cosine = _cosine(q, vector)
            if cosine >= min_cosine:
                hit = asdict(chunk)
                hit.pop("retrieval_text")
                hit.update(score=cosine, method="semantic", cosine=cosine,
                           evidence_role="reference_data_only")
                dense.append(hit)
        dense.sort(key=lambda h: (-h["score"], h["id"]))
        if method == "semantic":
            return dense[:k]
        return fuse(lexical, dense[:20], k=k, unique_topics=False)


def fuse(lexical, semantic, *, k=5, unique_topics=True):
    """RRF over provenance-checked lists; topic-level by default."""
    if type(k) is not int or not 1 <= k <= 20:
        raise ValueError("k")
    for ranking in (lexical, semantic):
        ids = [h["id"] for h in ranking]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate ranked id")
        if ids and not citation_gate(ranking, ids):
            raise ValueError("invalid ranking")
    if unique_topics:
        topic_hits = {}
        topic_scores = {}
        for source_index, ranking in enumerate((lexical, semantic)):
            seen = set()
            for rank, hit in enumerate(ranking, 1):
                ident = hit["topic"]
                if ident in seen:
                    continue
                seen.add(ident)
                topic_scores[ident] = topic_scores.get(ident, 0) + 1 / (60 + rank)
                if ident not in topic_hits or source_index == 1:
                    topic_hits[ident] = dict(hit)
        return [
            dict(topic_hits[ident], method="hybrid_rrf", score=topic_scores[ident])
            for ident in sorted(topic_scores, key=lambda t: (-topic_scores[t], t))[:k]
        ]
    hits = {}
    scores = {}
    for ranking in (lexical, semantic):
        for rank, hit in enumerate(ranking, 1):
            ident = hit["id"]
            hits[ident] = dict(hit)
            scores[ident] = scores.get(ident, 0) + 1 / (60 + rank)
    return [
        dict(hits[ident], method="hybrid_rrf", score=scores[ident])
        for ident in sorted(scores, key=lambda i: (-scores[i], i))[:k]
    ]
