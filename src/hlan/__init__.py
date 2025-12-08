"""HLAN package initialization."""

from .text import normalize_whitespace, tokenize_words, word_frequencies

__all__ = [
    "__version__",
    "normalize_whitespace",
    "tokenize_words",
    "word_frequencies",
]
__version__ = "0.1.0"
