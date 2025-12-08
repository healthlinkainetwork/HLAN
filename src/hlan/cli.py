"""Command-line helpers for working with HLAN text utilities."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, TextIO, Tuple

from .text import DEFAULT_STOPWORDS, ngram_frequencies, word_frequencies


def build_parser() -> argparse.ArgumentParser:
    """Construct an argument parser for the CLI."""

    parser = argparse.ArgumentParser(description="Compute word frequencies.")
    parser.add_argument(
        "text",
        nargs="?",
        help="text to analyze; defaults to stdin when not provided",
    )
    parser.add_argument(
        "-i",
        "--input-file",
        type=Path,
        help="path to a UTF-8 text file to analyze",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=None,
        help="limit output to the top N most frequent tokens",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="print total and unique counts before the frequencies",
    )
    parser.add_argument(
        "--ngrams",
        type=int,
        default=1,
        help="generate n-grams of the given size instead of single tokens",
    )
    parser.add_argument(
        "--stopword",
        action="append",
        default=None,
        help="stopword to ignore; can be repeated",
    )
    parser.add_argument(
        "--use-default-stopwords",
        action="store_true",
        help="apply a small built-in set of common stopwords",
    )
    return parser


def _load_text(args: argparse.Namespace, stdin: TextIO) -> str:
    if args.input_file:
        return args.input_file.read_text(encoding="utf-8")
    if args.text is not None:
        return args.text
    return stdin.read()


def _sorted_frequencies(freqs: dict[str, int]) -> List[Tuple[str, int]]:
    return sorted(freqs.items(), key=lambda item: (-item[1], item[0]))


def _collect_stopwords(args: argparse.Namespace) -> set[str]:
    stopwords: set[str] = set()

    if args.use_default_stopwords:
        stopwords.update(DEFAULT_STOPWORDS)
    if args.stopword:
        stopwords.update(word.lower() for word in args.stopword)

    return stopwords


def _compute_frequencies(text: str, args: argparse.Namespace) -> Dict[str, int]:
    stopwords = _collect_stopwords(args)

    if args.ngrams == 1:
        freqs = word_frequencies(text, stopwords=stopwords)
    else:
        freqs = ngram_frequencies(text, n=args.ngrams, stopwords=stopwords)

    return freqs


def _print_summary(freqs: Dict[str, int], top: int | None, stdout: TextIO) -> None:
    total = sum(freqs.values())
    unique = len(freqs)
    ordered = _sorted_frequencies(freqs)
    top_limit = top if top is not None else 5
    top_tokens = ordered[:top_limit]

    print("# Summary", file=stdout)
    print(f"total\t{total}", file=stdout)
    print(f"unique\t{unique}", file=stdout)
    for token, count in top_tokens:
        print(f"top\t{token}\t{count}", file=stdout)
    print("# Frequencies", file=stdout)


def run(
    argv: List[str],
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
) -> None:
    """Entry point that accepts an argument list for easier testing."""

    stdin = stdin if stdin is not None else sys.stdin
    stdout = stdout if stdout is not None else sys.stdout

    parser = build_parser()
    args = parser.parse_args(argv)

    if args.top is not None and args.top <= 0:
        raise SystemExit("--top must be a positive integer")
    if args.ngrams <= 0:
        raise SystemExit("--ngrams must be a positive integer")

    text = _load_text(args, stdin)
    raw_frequencies = _compute_frequencies(text, args)
    frequencies = _sorted_frequencies(raw_frequencies)

    if args.top:
        frequencies = frequencies[: args.top]

    if args.summary:
        _print_summary(raw_frequencies, args.top, stdout)

    for word, count in frequencies:
        print(f"{word}\t{count}", file=stdout)


def main() -> None:
    """Console script entry point."""

    run(sys.argv[1:])
