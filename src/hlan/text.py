"""Text utilities for the HLAN project.

These helpers cover basic normalization and tokenization so the rest of the
project can focus on higher-level analysis.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, Iterable, List, Sequence


_WHITESPACE_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"[\w']+")

# Small built-in set of common English stopwords to avoid pulling in external
# dependencies for now. The list can be expanded as needs become clearer.
DEFAULT_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "in",
    "into",
    "is",
    "it",
    "no",
    "not",
    "of",
    "on",
    "or",
    "such",
    "that",
    "the",
    "their",
    "then",
    "there",
    "these",
    "they",
    "this",
    "to",
    "was",
    "will",
    "with",
}


def normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace and strip surrounding spaces.

    Args:
        text: Arbitrary user-provided text.

    Returns:
        Text with redundant whitespace collapsed to a single space and trimmed.
    """

    return _WHITESPACE_RE.sub(" ", text).strip()


def tokenize_words(text: str) -> List[str]:
    """Split text into lowercase word tokens.

    Args:
        text: Text to tokenize.

    Returns:
        List of lowercase words. Punctuation is ignored and contractions are
        kept (e.g., "don't" -> "don't").
    """

    normalized = normalize_whitespace(text).lower()
    return _WORD_RE.findall(normalized)


def filter_stopwords(tokens: Sequence[str], stopwords: Iterable[str] | None = None) -> List[str]:
    """Drop stopwords from the provided token sequence."""

    if not stopwords:
        return list(tokens)

    stopword_set = {word.lower() for word in stopwords}
    return [token for token in tokens if token.lower() not in stopword_set]


def word_frequencies(text: str, stopwords: Iterable[str] | None = None) -> Dict[str, int]:
    """Calculate word frequencies for the supplied text, optionally dropping stopwords.

    Args:
        text: Text to analyze.
        stopwords: Stopwords to remove before counting. If ``None`` or empty,
            tokens are counted as-is.

    Returns:
        Mapping of token -> count.
    """

    tokens = tokenize_words(text)
    filtered = filter_stopwords(tokens, stopwords)
    return dict(Counter(filtered))


def count_tokens(tokens: Sequence[str]) -> Dict[str, int]:
    """Count occurrences in a token sequence."""

    return dict(Counter(tokens))


def ngram_tokens(tokens: Sequence[str], n: int) -> List[str]:
    """Create whitespace-joined n-gram tokens from a base token sequence."""

    if n <= 0:
        raise ValueError("n must be a positive integer")
    if n == 1:
        return list(tokens)

    return [" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]


def ngram_frequencies(
    text: str, n: int = 2, stopwords: Iterable[str] | None = None
) -> Dict[str, int]:
    """Calculate n-gram frequencies for the supplied text.

    Args:
        text: Text to analyze.
        n: Size of each n-gram. Must be positive.
        stopwords: Optional stopwords to remove before generating n-grams.

    Returns:
        Mapping of whitespace-joined n-gram -> count.
    """

    if n <= 0:
        raise ValueError("n must be a positive integer")

    tokens = tokenize_words(text)
    filtered = filter_stopwords(tokens, stopwords)
    grams = ngram_tokens(filtered, n)
    return dict(Counter(grams))
