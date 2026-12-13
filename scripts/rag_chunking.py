"""Deterministic section-aware chunking for German learning evidence.

Short records stay atomic. Long sections split at sentence boundaries where
possible and receive bounded within-section overlap. Independent sections are
never blended or overlapped.
"""
from dataclasses import dataclass
import re

CHUNKING_VERSION = "section-aware-v1"
DEFAULT_MAX_WORDS = 180
DEFAULT_OVERLAP_WORDS = 24

_WORD = re.compile(r"\S+", re.UNICODE)
_SENTENCE_END = re.compile(r"""[.!?…]["'»”’)]?$""")


@dataclass(frozen=True)
class TextSegment:
    text: str
    part_index: int
    part_count: int
    start_word: int
    end_word: int
    overlap_words: int

    @property
    def word_count(self):
        return self.end_word - self.start_word

    @property
    def char_count(self):
        return len(self.text)


def split_section(text, *, max_words=DEFAULT_MAX_WORDS,
                  overlap_words=DEFAULT_OVERLAP_WORDS):
    """Split one semantic section; return source-relative word offsets.

    The maximum is measured in whitespace-delimited words. Sentence endings
    are preferred near the end of each window. Overlap is applied only between
    pieces of this same section; callers must not combine separate fields.
    The E5 tokenizer performs a second, authoritative 512-token check.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("non-empty section text required")
    if type(max_words) is not int or max_words < 16:
        raise ValueError("max_words must be an integer >= 16")
    if (type(overlap_words) is not int or overlap_words < 0
            or overlap_words > max_words // 2):
        raise ValueError("overlap_words must be between zero and half max_words")

    raw = text.strip()
    matches = list(_WORD.finditer(raw))
    total = len(matches)
    if total <= max_words:
        return (TextSegment(raw, 1, 1, 0, total, 0),)

    windows = []
    start = 0
    while start < total:
        hard_end = min(start + max_words, total)
        end = hard_end
        if hard_end < total:
            search_floor = max(start + 1, hard_end - max(8, max_words // 5))
            for candidate in range(hard_end, search_floor - 1, -1):
                if _SENTENCE_END.search(matches[candidate - 1].group()):
                    end = candidate
                    break
        if end <= start:
            end = hard_end

        first_char = matches[start].start()
        last_char = matches[end - 1].end()
        windows.append((raw[first_char:last_char], start, end))

        if end == total:
            break
        next_start = end - overlap_words
        if next_start <= start:
            next_start = start + 1
        start = next_start

    count = len(windows)
    segments = []
    previous_end = None
    for index, (chunk_text, start_word, end_word) in enumerate(windows, 1):
        actual_overlap = 0 if previous_end is None else max(0, previous_end - start_word)
        segments.append(TextSegment(
            text=chunk_text,
            part_index=index,
            part_count=count,
            start_word=start_word,
            end_word=end_word,
            overlap_words=actual_overlap,
        ))
        previous_end = end_word
    return tuple(segments)
