"""Core text analysis utilities for the HLAN project."""

from collections import Counter
from dataclasses import dataclass
from typing import List

from .text import normalize_whitespace, word_frequencies


@dataclass
class TextSummary:
    """Lightweight summary of a text payload."""

    total_tokens: int
    unique_tokens: int
    top_tokens: List[tuple]


def summarize_text(
    text: str,
    top: int = 10,
    stopwords=None,
    stemmer=None,
    lemmatizer=None,
) -> TextSummary:
    """Summarize a text payload using the existing analyzers.

    Args:
        text: Raw text to analyze.
        top: Maximum number of most frequent tokens to include in the summary.
        stopwords: Optional stopwords to remove before counting tokens.
        stemmer: Optional stemming function applied before lemmatization.
        lemmatizer: Optional lemmatizer applied after stemming.

    Returns:
        ``TextSummary`` with total token count, number of unique tokens, and the
        most frequent tokens (token, count) sorted by descending count then
        alphabetically.

    Raises:
        ValueError: If ``top`` is negative.
    """

    if top < 0:
        raise ValueError("top must be non-negative")

    cleaned = normalize_whitespace(text)
    frequencies = word_frequencies(
        cleaned, stopwords=stopwords, stemmer=stemmer, lemmatizer=lemmatizer
    )
    total = sum(frequencies.values())
    unique = len(frequencies)

    # Ensure deterministic ordering for equal counts by sorting tokens
    # alphabetically after descending frequency.
    counter = Counter(frequencies)
    ordered = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    most_common = ordered[:top] if top else []

    return TextSummary(total_tokens=total, unique_tokens=unique, top_tokens=most_common)
"""Core utilities for the HLAN project."""


def hello(name: str = "world") -> str:
    """Return a friendly greeting.

    Args:
        name: Name to greet.

    Returns:
        Greeting string.
    """
    return f"Hello, {name}!"
