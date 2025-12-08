"""Tests for text utilities."""

import pytest

from hlan.text import (
    DEFAULT_STOPWORDS,
    filter_stopwords,
    ngram_frequencies,
    ngram_tokens,
    normalize_whitespace,
    tokenize_words,
    word_frequencies,
)


@pytest.mark.parametrize(
    "raw,expected",
    [
        (" leading and   spaced   text  \n", "leading and spaced text"),
        ("single", "single"),
        ("\tTabs\r\n and\nnewlines", "Tabs and newlines"),
    ],
)
def test_normalize_whitespace(raw, expected):
    assert normalize_whitespace(raw) == expected


def test_tokenize_words_lowercases_and_strips_punctuation():
    text = "Hello, World! This isn't--complicated."
    assert tokenize_words(text) == ["hello", "world", "this", "isn't", "complicated"]


def test_word_frequencies_counts_tokens():
    text = "Repeat repeat repeat, and count count!"
    assert word_frequencies(text) == {"repeat": 3, "and": 1, "count": 2}


def test_word_frequencies_with_stopwords():
    text = "This is a tiny example of stopword filtering"
    freqs = word_frequencies(text, stopwords=DEFAULT_STOPWORDS)

    assert freqs == {"tiny": 1, "example": 1, "stopword": 1, "filtering": 1}


def test_ngram_generation_and_counts():
    text = "a b c d"
    grams = ngram_tokens(["a", "b", "c", "d"], 2)
    assert grams == ["a b", "b c", "c d"]

    freqs = ngram_frequencies(text, n=3)
    assert freqs == {"a b c": 1, "b c d": 1}


def test_filter_stopwords_strips_matches_case_insensitively():
    tokens = ["Keep", "this", "and", "That"]
    cleaned = filter_stopwords(tokens, stopwords={"and", "that"})

    assert cleaned == ["Keep", "this"]


def test_ngram_requires_positive_size():
    with pytest.raises(ValueError):
        ngram_tokens(["alpha"], 0)
