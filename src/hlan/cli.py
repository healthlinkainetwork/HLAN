"""Command-line helpers for working with HLAN text utilities."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, TextIO, Tuple

from .text import word_frequencies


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
    return parser


def _load_text(args: argparse.Namespace, stdin: TextIO) -> str:
    if args.input_file:
        return args.input_file.read_text(encoding="utf-8")
    if args.text is not None:
        return args.text
    return stdin.read()


def _sorted_frequencies(freqs: dict[str, int]) -> List[Tuple[str, int]]:
    return sorted(freqs.items(), key=lambda item: (-item[1], item[0]))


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

    text = _load_text(args, stdin)
    frequencies = _sorted_frequencies(word_frequencies(text))

    if args.top:
        frequencies = frequencies[: args.top]

    for word, count in frequencies:
        print(f"{word}\t{count}", file=stdout)


def main() -> None:
    """Console script entry point."""

    run(sys.argv[1:])
