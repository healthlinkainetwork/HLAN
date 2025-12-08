"""HLAN package initialization."""

__version__ = "0.1.0"

from .text import normalize_whitespace, tokenize_words, word_frequencies

__all__ = [
    "__version__",
    "normalize_whitespace",
    "tokenize_words",
    "word_frequencies",
]
