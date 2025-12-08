"""HLAN package initialization."""

__version__ = "0.1.0"

from .core import summarize_text, TextSummary
from .text import (
    DEFAULT_STOPWORDS,
    STOPWORD_PRESETS,
    fetch_stopwords,
    filter_stopwords,
    load_stopword_presets,
    filter_stopwords,
    load_stopwords,
    lemmatize_token,
    lemmatize_tokens,
    normalize_whitespace,
    ngram_frequencies,
    stream_frequencies,
    stem_token,
    stem_tokens,
    tokenize_words,
    word_frequencies,
)

__all__ = [
    "__version__",
    "TextSummary",
    "summarize_text",
    "DEFAULT_STOPWORDS",
    "STOPWORD_PRESETS",
    "fetch_stopwords",
    "filter_stopwords",
    "load_stopword_presets",
    "filter_stopwords",
    "load_stopwords",
    "lemmatize_token",
    "lemmatize_tokens",
    "normalize_whitespace",
    "ngram_frequencies",
    "stream_frequencies",
    "stem_token",
    "stem_tokens",
    "tokenize_words",
    "word_frequencies",
]
__all__ = ["__version__"]
__version__ = "0.1.0"
