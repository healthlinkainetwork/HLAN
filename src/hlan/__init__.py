"""HLAN package initialization."""

__version__ = "0.1.0"

from .core import summarize_text, TextSummary
from .text import (
    DEFAULT_STOPWORDS,
    filter_stopwords,
    normalize_whitespace,
    ngram_frequencies,
    tokenize_words,
    word_frequencies,
)

__all__ = [
    "__version__",
    "TextSummary",
    "summarize_text",
    "DEFAULT_STOPWORDS",
    "filter_stopwords",
    "normalize_whitespace",
    "ngram_frequencies",
    "tokenize_words",
    "word_frequencies",
]
