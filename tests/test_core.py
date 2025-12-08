"""Tests for the core text summary helpers."""

import pytest

from hlan.core import summarize_text, TextSummary
from hlan.text import lemmatize_token, stem_token


def test_summarize_text_counts_tokens():
    text = "One fish two fish red fish blue fish"
    summary = summarize_text(text, top=3)

    assert isinstance(summary, TextSummary)
    assert summary.total_tokens == 8
    assert summary.unique_tokens == 5
    assert summary.top_tokens == [("fish", 4), ("blue", 1), ("one", 1)]


def test_summarize_text_allows_zero_top():
    summary = summarize_text("alpha beta gamma", top=0)

    assert summary.total_tokens == 3
    assert summary.unique_tokens == 3
    assert summary.top_tokens == []


def test_summarize_text_rejects_negative_top():
    with pytest.raises(ValueError):
        summarize_text("text", top=-1)


def test_summarize_text_respects_stopwords():
    summary = summarize_text("Skip these stopwords and keep words", stopwords={"these", "and"})

    assert summary.total_tokens == 4
    assert summary.unique_tokens == 4


def test_summarize_text_supports_stemming():
    summary = summarize_text("jumping jumped", stemmer=stem_token)

    assert summary.top_tokens[0] == ("jump", 2)


def test_summarize_text_supports_lemmatization():
    summary = summarize_text("men and women", lemmatizer=lemmatize_token)

    assert ("man", 1) in summary.top_tokens
"""Basic tests for the core utilities."""

from hlan.core import hello


def test_hello_default():
    assert hello() == "Hello, world!"


def test_hello_custom_name():
    assert hello("Developer") == "Hello, Developer!"
