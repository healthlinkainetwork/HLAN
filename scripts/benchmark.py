"""Lightweight benchmarking helper for HLAN analyzers."""

from __future__ import annotations

import sys
import time
from pathlib import Path

from hlan.text import (
    DEFAULT_STOPWORDS,
    filter_stopwords,
    ngram_frequencies,
    tokenize_words,
    word_frequencies,
)


def _timed(label: str, func) -> None:
    start = time.perf_counter()
    tokens, freqs = func()
    elapsed = time.perf_counter() - start
    rate = len(tokens) / elapsed if elapsed else float("inf")
    print(f"{label}: {elapsed:.4f}s ({rate:,.0f} tokens/sec, {len(freqs)} unique)")


def main(path: Path) -> None:
    text = path.read_text(encoding="utf-8")

    print(f"Benchmarking {path} ({len(text)} chars)")
    tokens = tokenize_words(text)

    _timed("words", lambda: (tokens, word_frequencies(text)))
    _timed(
        "words + stopwords",
        lambda: (
            filter_stopwords(tokens, DEFAULT_STOPWORDS),
            word_frequencies(text, stopwords=DEFAULT_STOPWORDS),
        ),
    )
    _timed(
        "trigrams",
        lambda: (tokens, ngram_frequencies(text, n=3)),
    )


def cli(argv: list[str]) -> None:
    if len(argv) != 1:
        print("Usage: python scripts/benchmark.py <text-file>")
        raise SystemExit(1)

    path = Path(argv[0])
    if not path.is_file():
        print(f"Path {path} is not a file")
        raise SystemExit(1)

    main(path)


if __name__ == "__main__":
    cli(sys.argv[1:])
