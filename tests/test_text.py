"""Tests for text utilities."""

import pytest

from hlan.text import normalize_whitespace, tokenize_words, word_frequencies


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
