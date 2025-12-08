"""Command-line helpers for working with HLAN text utilities."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, TextIO, Tuple

from .text import (
    DEFAULT_STOPWORDS,
    STOPWORD_PRESETS,
    fetch_stopwords,
    lemmatize_token,
    load_stopword_presets,
    lemmatize_token,
    load_stopwords,
    ngram_frequencies,
    stem_token,
    word_frequencies,
)


SCHEMA_FIELDS: Tuple[str, str, str] = ("section", "token", "count")
METADATA_FIELDS: Tuple[str, ...] = (
    "input",
    "ngrams",
    "stem",
    "lemmatize",
    "stopword_count",
    "stopword_sources",
    "stopword_presets",
    "stopword_urls",
    "summary",
    "top",
    "output_format",
    "tokens_total",
    "tokens_unique",
)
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
        "--stopword-file",
        action="append",
        type=Path,
        default=None,
        help="path to a file containing newline-delimited stopwords; can be repeated",
    )
    parser.add_argument(
        "--stopword-dir",
        action="append",
        type=Path,
        default=None,
        help="path to a directory of stopword files (non-recursive); can be repeated",
    )
    parser.add_argument(
        "--stopword-preset",
        action="append",
        choices=sorted(STOPWORD_PRESETS.keys()),
        default=None,
        help="choose a built-in stopword preset; can be repeated",
    )
    parser.add_argument(
        "--stopword-url",
        action="append",
        default=None,
        help="URL containing newline-delimited stopwords; can be repeated",
    )
    parser.add_argument(
        "--use-default-stopwords",
        action="store_true",
        help="apply a small built-in set of common stopwords",
    )
    parser.add_argument(
        "--stem",
        action="store_true",
        help="enable lightweight stemming to group similar tokens",
    )
    parser.add_argument(
        "--lemmatize",
        action="store_true",
        help="apply lightweight lemmatization after stemming",
    )
    parser.add_argument(
        "--output",
        choices=["text", "tsv", "csv", "json"],
        default="text",
        help="select output format (text is tab-delimited)",
    )
    parser.add_argument(
        "--include-metadata",
        action="store_true",
        help="include input/options metadata in JSON/CSV/TSV outputs",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="suppress non-critical warnings (e.g., missing stopword files)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="emit extra context (metadata) to stderr for debugging",
    )
    return parser


def _load_text(args: argparse.Namespace, stdin: TextIO) -> Tuple[str, str]:
    if args.input_file:
        return args.input_file.read_text(encoding="utf-8"), f"file:{args.input_file}"
    if args.text is not None:
        return args.text, "argument"
    return stdin.read(), "stdin"
    return parser


def _load_text(args: argparse.Namespace, stdin: TextIO) -> str:
    if args.input_file:
        return args.input_file.read_text(encoding="utf-8")
    if args.text is not None:
        return args.text
    return stdin.read()


def _sorted_frequencies(freqs: dict[str, int]) -> List[Tuple[str, int]]:
    return sorted(freqs.items(), key=lambda item: (-item[1], item[0]))


def _collect_stopwords(args: argparse.Namespace) -> Tuple[set[str], List[str], List[str]]:
    stopwords: set[str] = set()
    warnings: List[str] = []
    sources: List[str] = []

    if args.use_default_stopwords:
        stopwords.update(DEFAULT_STOPWORDS)
        sources.append("default")
    if args.stopword_preset:
        stopwords.update(load_stopword_presets(args.stopword_preset, warnings=warnings))
        sources.extend(f"preset:{preset}" for preset in args.stopword_preset)
    if args.stopword:
        stopwords.update(word.lower() for word in args.stopword)
        sources.append("inline")
    if args.stopword_file:
        stopwords.update(load_stopwords(args.stopword_file, warnings=warnings))
        sources.extend(str(path) for path in args.stopword_file)
    if args.stopword_dir:
        stopwords.update(load_stopwords(args.stopword_dir, warnings=warnings))
        sources.extend(f"dir:{path}" for path in args.stopword_dir)
    if args.stopword_url:
        stopwords.update(fetch_stopwords(args.stopword_url, warnings=warnings))
        sources.extend(f"url:{url}" for url in args.stopword_url)

    return stopwords, warnings, sources


def _compute_frequencies(
    text: str, args: argparse.Namespace, stopwords: set[str]
) -> Dict[str, int]:
    stemmer = stem_token if args.stem else None
    lemmatizer = lemmatize_token if args.lemmatize else None

    if args.ngrams == 1:
        freqs = word_frequencies(
            text, stopwords=stopwords, stemmer=stemmer, lemmatizer=lemmatizer
        )
    else:
        freqs = ngram_frequencies(
            text,
            n=args.ngrams,
            stopwords=stopwords,
            stemmer=stemmer,
            lemmatizer=lemmatizer,
        )

    return freqs


def _summary_rows(freqs: Dict[str, int], top: int | None) -> List[Tuple[str, str, int]]:
    total = sum(freqs.values())
    unique = len(freqs)
    ordered = _sorted_frequencies(freqs)
    top_limit = top if top is not None else 5
    top_tokens = ordered[:top_limit]

    rows: List[Tuple[str, str, int]] = [
        ("summary", "total", total),
        ("summary", "unique", unique),
    ]
    for token, count in top_tokens:
        rows.append(("summary_top", token, count))
    return rows


def _print_summary(freqs: Dict[str, int], top: int | None, stdout: TextIO) -> None:
    rows = _summary_rows(freqs, top)

    print("# Summary", file=stdout)
    for section, token, count in rows:
        if section == "summary":
            print(f"{token}\t{count}", file=stdout)
        else:
            print(f"top\t{token}\t{count}", file=stdout)
    print("# Frequencies", file=stdout)


def _emit_table(rows: List[Tuple[str, str, str]], stdout: TextIO, delimiter: str) -> None:
    print(f"section{delimiter}token{delimiter}count", file=stdout)
    for section, token, value in rows:
        print(f"{section}{delimiter}{token}{delimiter}{value}", file=stdout)


def _emit_json(
    summary_rows: List[Tuple[str, str, int]],
    frequency_rows: List[Tuple[str, str, int]],
    metadata: Dict[str, object] | None,
    stdout: TextIO,
) -> None:
    import json

    summary = [
        {"section": section, "token": token, "count": count}
        for section, token, count in summary_rows
    ]
    freqs = [
        {"section": section, "token": token, "count": count}
        for section, token, count in frequency_rows
    ]

    payload: Dict[str, object] = {"summary": summary, "frequencies": freqs}
    if metadata:
        payload["metadata"] = metadata

    json.dump(payload, stdout, indent=2)
    stdout.write("\n")


def _metadata_rows(metadata: Dict[str, object]) -> List[Tuple[str, str, str]]:
    return [("meta", key, str(value)) for key, value in metadata.items()]


def _format_summary_rows(rows: List[Tuple[str, str, int]]) -> List[Tuple[str, str, str]]:
    return [(section, token, str(count)) for section, token, count in rows]


def _frequency_rows(frequencies: List[Tuple[str, int]]) -> List[Tuple[str, str, int]]:
    return [("frequency", token, count) for token, count in frequencies]


def _format_frequency_rows(rows: List[Tuple[str, str, int]]) -> List[Tuple[str, str, str]]:
    return [(section, token, str(count)) for section, token, count in rows]


def _build_metadata(
    args: argparse.Namespace,
    stopwords: set[str],
    stopword_sources: List[str],
    text_source: str,
    frequencies: Dict[str, int],
) -> Dict[str, object]:
    return {
        "input": text_source,
        "ngrams": args.ngrams,
        "stem": bool(args.stem),
        "lemmatize": bool(args.lemmatize),
        "stopword_count": len(stopwords),
        "stopword_sources": stopword_sources,
        "stopword_presets": args.stopword_preset or [],
        "stopword_urls": args.stopword_url or [],
        "summary": bool(args.summary),
        "top": args.top,
        "output_format": args.output,
        "tokens_total": sum(frequencies.values()),
        "tokens_unique": len(frequencies),
    }
    return {field: metadata_values[field] for field in METADATA_FIELDS}


def run(
    argv: List[str],
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> None:
    """Entry point that accepts an argument list for easier testing."""

    stdin = stdin if stdin is not None else sys.stdin
    stdout = stdout if stdout is not None else sys.stdout
    stderr = stderr if stderr is not None else sys.stderr

    parser = build_parser()
    args = parser.parse_args(argv)

    if args.top is not None and args.top <= 0:
        raise SystemExit("--top must be a positive integer")
    if args.ngrams <= 0:
        raise SystemExit("--ngrams must be a positive integer")

    text, text_source = _load_text(args, stdin)
    stopwords, stopword_warnings, stopword_sources = _collect_stopwords(args)
    for warning in stopword_warnings:
        print(f"warning: {warning}", file=stderr)

    raw_frequencies = _compute_frequencies(text, args, stopwords)
    frequencies = _sorted_frequencies(raw_frequencies)

    text = _load_text(args, stdin)
    frequencies = _sorted_frequencies(word_frequencies(text))

    if args.top:
        frequencies = frequencies[: args.top]

    summary_rows: List[Tuple[str, str, int]] = []
    if args.summary:
        summary_rows = _summary_rows(raw_frequencies, args.top)

    frequency_rows = _frequency_rows(frequencies)
    metadata = None
    if args.include_metadata and args.output != "text":
        metadata = _build_metadata(args, stopwords, stopword_sources, text_source, raw_frequencies)

    if args.output == "json":
        _emit_json(summary_rows, frequency_rows, metadata, stdout)
    elif args.output in {"csv", "tsv"}:
        delimiter = "," if args.output == "csv" else "\t"
        table_rows: List[Tuple[str, str, str]] = []
        if metadata:
            table_rows.extend(_metadata_rows(metadata))
        table_rows.extend(_format_summary_rows(summary_rows))
        table_rows.extend(_format_frequency_rows(frequency_rows))
        _emit_table(table_rows, stdout, delimiter)
    else:
        if args.summary:
            _print_summary(raw_frequencies, args.top, stdout)
        for word, count in frequencies:
            print(f"{word}\t{count}", file=stdout)
    for word, count in frequencies:
        print(f"{word}\t{count}", file=stdout)


def main() -> None:
    """Console script entry point."""

    run(sys.argv[1:])
