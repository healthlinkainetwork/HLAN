"""Tests for text utilities."""

from pathlib import Path

import pytest

from hlan.text import (
    DEFAULT_STOPWORDS,
    STOPWORD_PRESETS,
    fetch_stopwords,
    filter_stopwords,
    load_stopword_presets,
    filter_stopwords,
    load_stopwords,
    lemmatize_token,
    lemmatize_tokens,
    ngram_frequencies,
    ngram_tokens,
    normalize_whitespace,
    stream_frequencies,
    stem_token,
    stem_tokens,
    tokenize_words,
    word_frequencies,
)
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


def test_load_stopwords_reads_files_and_directories(tmp_path: Path):
    file_one = tmp_path / "one.txt"
    file_one.write_text("Alpha\nbeta", encoding="utf-8")
    nested_dir = tmp_path / "custom"
    nested_dir.mkdir()
    (nested_dir / "more.txt").write_text("Gamma\nBeta\n", encoding="utf-8")

    loaded = load_stopwords([file_one, nested_dir])

    assert loaded == {"alpha", "beta", "gamma"}


def test_word_frequencies_can_stem_tokens():
    text = "running runner runs"
    freqs = word_frequencies(text, stemmer=stem_token)

    assert freqs == {"run": 2, "runner": 1}


def test_stem_tokens_accepts_custom_stemmer():
    tokens = ["tested", "testing"]
    custom = lambda token: token[:-1]  # noqa: E731

    assert stem_tokens(tokens, stemmer=custom) == ["teste", "testin"]


def test_ngram_requires_positive_size():
    with pytest.raises(ValueError):
        ngram_tokens(["alpha"], 0)


def test_load_stopwords_emits_warnings_for_missing_and_empty(tmp_path: Path):
    missing = tmp_path / "missing.txt"
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("\n\n", encoding="utf-8")
    stopword_dir = tmp_path / "dir"
    stopword_dir.mkdir()

    warnings: list[str] = []
    loaded = load_stopwords([missing, empty_file, stopword_dir], warnings=warnings)

    assert loaded == set()
    assert "does not exist" in warnings[0]
    assert any("empty" in message for message in warnings)
    assert any("contained no files" in message for message in warnings)


def test_load_stopword_presets_and_warn_on_unknown():
    warnings: list[str] = []
    loaded = load_stopword_presets(
        ["minimal", "extended", "tech", "finance", "healthcare", "unknown"], warnings=warnings
    )

    assert "unknown" in warnings[0].lower()
    assert STOPWORD_PRESETS["minimal"].issubset(loaded)
    assert STOPWORD_PRESETS["extended"].issubset(loaded)
    assert STOPWORD_PRESETS["tech"].issubset(loaded)
    assert STOPWORD_PRESETS["finance"].issubset(loaded)
    assert STOPWORD_PRESETS["healthcare"].issubset(loaded)


def test_fetch_stopwords_supports_file_urls(tmp_path: Path):
    path = tmp_path / "stop.txt"
    path.write_text("Alpha\nBravo", encoding="utf-8")

    fetched = fetch_stopwords([path.as_uri()])

    assert fetched == {"alpha", "bravo"}


def test_lemmatize_tokens_handles_irregulars_and_plurals():
    tokens = [
        "Mice",
        "stories",
        "knives",
        "trains",
        "data",
        "people",
        "indices",
        "diagnoses",
        "matrices",
        "vertices",
        "securities",
        "equities",
        "technologies",
        "went",
    ]
    lemmas = lemmatize_tokens(tokens)

    assert lemmas == [
        "mouse",
        "story",
        "knife",
        "train",
        "datum",
        "person",
        "index",
        "diagnosis",
        "matrix",
        "vertex",
        "security",
        "equity",
        "technology",
        "go",
    ]
def test_lemmatize_tokens_handles_irregulars_and_plurals():
    tokens = ["Mice", "stories", "knives", "trains"]
    lemmas = lemmatize_tokens(tokens)

    assert lemmas == ["mouse", "story", "knife", "train"]


def test_word_frequencies_supports_lemmatization():
    text = "Geese geese were flying"
    freqs = word_frequencies(text, lemmatizer=lemmatize_token)

    assert freqs == {"goose": 2, "were": 1, "flying": 1}


def test_fetch_stopwords_uses_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    calls: list[str] = []

    def fake_urlopen(url: str, timeout: int = 5):  # noqa: ANN001
        calls.append(url)

        class DummyResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):  # noqa: ANN001
                return b"Alpha\nBeta"

        return DummyResponse()

    monkeypatch.setattr("hlan.text.request.urlopen", fake_urlopen)

    cache_dir = tmp_path / "cache"
    first = fetch_stopwords(["http://example.com/stop.txt"], cache_dir=cache_dir)
    second = fetch_stopwords(["http://example.com/stop.txt"], cache_dir=cache_dir)

    assert calls == ["http://example.com/stop.txt"]
    assert first == {"alpha", "beta"} and second == first


def test_fetch_stopwords_refreshes_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    responses = [b"one", b"two"]

    def fake_urlopen(url: str, timeout: int = 5):  # noqa: ANN001
        payload = responses.pop(0)

        class DummyResponse:
            def __init__(self, data: bytes):
                self.data = data

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):  # noqa: ANN001
                return self.data

        return DummyResponse(payload)

    monkeypatch.setattr("hlan.text.request.urlopen", fake_urlopen)

    cache_dir = tmp_path / "cache"
    initial = fetch_stopwords(["http://example.com/p.txt"], cache_dir=cache_dir)
    refreshed = fetch_stopwords(
        ["http://example.com/p.txt"], cache_dir=cache_dir, refresh_cache=True
    )

    assert initial == {"one"}
    assert refreshed == {"two"}


def test_fetch_stopwords_falls_back_to_cache_on_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    cache_dir = tmp_path / "cache"

    def fake_urlopen(url: str, timeout: int = 5):  # noqa: ANN001
        raise TimeoutError("boom")

    monkeypatch.setattr("hlan.text.request.urlopen", fake_urlopen)

    from hlan import text as text_module

    cached_path = text_module._cache_path_for_url("http://example.com/seed", cache_dir)
    cached_path.parent.mkdir(parents=True, exist_ok=True)
    cached_path.write_text("cached", encoding="utf-8")

    warnings: list[str] = []
    fetched = fetch_stopwords(
        ["http://example.com/seed"], cache_dir=cache_dir, warnings=warnings, refresh_cache=True
    )

    assert fetched == {"cached"}
    assert any("cached content" in warning for warning in warnings)


def test_stream_frequencies_matches_non_streaming(tmp_path: Path):
    content = "Alpha beta beta\nGamma alpha"
    path = tmp_path / "text.txt"
    path.write_text(content, encoding="utf-8")

    with path.open("r", encoding="utf-8") as stream:
        streamed = stream_frequencies(stream, stopwords={"alpha"})

    assert streamed == word_frequencies(content, stopwords={"alpha"})


def test_stream_frequencies_supports_ngrams(tmp_path: Path):
    content = "one two three\nfour"
    path = tmp_path / "text.txt"
    path.write_text(content, encoding="utf-8")

    with path.open("r", encoding="utf-8") as stream:
        grams = stream_frequencies(stream, n=2, stopwords={"two"})

    assert grams == {"one three": 1, "three four": 1}
