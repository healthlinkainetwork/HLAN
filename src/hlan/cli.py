"""Command-line helpers for working with HLAN text utilities."""

from __future__ import annotations

import argparse
import io
import os
import sys
from pathlib import Path
from typing import Dict, List, TextIO, Tuple
import tomllib

from .text import (
    DEFAULT_STOPWORDS,
    STOPWORD_PRESETS,
    fetch_stopwords,
    lemmatize_token,
    load_stopword_presets,
    load_stopwords,
    ngram_frequencies,
    stream_frequencies,
    stem_token,
    word_frequencies,
)


CONFIG_ENV_VAR = "HLAN_CONFIG"
DEFAULT_CONFIG_PATH = Path.home() / ".config" / "hlan" / "config.toml"

SCHEMA_FIELDS: Tuple[str, str, str] = ("section", "token", "count")
SCHEMA_VERSION = "1.1"
METADATA_FIELDS: Tuple[str, ...] = (
    "schema_version",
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
    "stream",
    "config_path",
    "stopword_cache_dir",
)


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
        "--config",
        type=Path,
        help="path to a TOML config file providing default options",
    )
    parser.add_argument(
        "--no-config",
        action="store_true",
        help="ignore config defaults even if a config file is present",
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
        "--list-stopword-presets",
        action="store_true",
        help="list available stopword presets and exit",
    )
    parser.add_argument(
        "--stopword-url",
        action="append",
        default=None,
        help="URL containing newline-delimited stopwords; can be repeated",
    )
    parser.add_argument(
        "--stopword-cache-dir",
        type=Path,
        help="directory to cache fetched stopword URLs",
    )
    parser.add_argument(
        "--refresh-stopword-cache",
        action="store_true",
        help="force refresh of cached stopword URLs",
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
        "--stream",
        action="store_true",
        help="process input as a stream to reduce memory usage",
    )
    parser.add_argument(
        "--output",
        choices=["text", "tsv", "csv", "json"],
        default="text",
        help="select output format (text is tab-delimited)",
    )
    parser.add_argument(
        "--output-file",
        type=Path,
        help="write output to a file instead of stdout",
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
    parser.add_argument(
        "--describe-schema",
        action="store_true",
        help="print structured output schema (fields + metadata order) and exit",
    )
    return parser


def _load_text(args: argparse.Namespace, stdin: TextIO) -> Tuple[str, str]:
    if args.input_file:
        return args.input_file.read_text(encoding="utf-8"), f"file:{args.input_file}"
    if args.text is not None:
        return args.text, "argument"
    return stdin.read(), "stdin"


def _load_stream(args: argparse.Namespace, stdin: TextIO) -> Tuple[TextIO, str]:
    if args.input_file:
        return args.input_file.open("r", encoding="utf-8"), f"file:{args.input_file}"
    if args.text is not None:
        return io.StringIO(args.text), "argument"
    return stdin, "stdin"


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
        stopwords.update(
            fetch_stopwords(
                args.stopword_url,
                warnings=warnings,
                cache_dir=args.stopword_cache_dir,
                refresh_cache=args.refresh_stopword_cache,
            )
        )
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


def _compute_streaming_frequencies(
    stream: TextIO, args: argparse.Namespace, stopwords: set[str]
) -> Dict[str, int]:
    stemmer = stem_token if args.stem else None
    lemmatizer = lemmatize_token if args.lemmatize else None

    return stream_frequencies(
        stream,
        n=args.ngrams,
        stopwords=stopwords,
        stemmer=stemmer,
        lemmatizer=lemmatizer,
    )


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
    print(delimiter.join(SCHEMA_FIELDS), file=stdout)
    for section, token, value in rows:
        print(delimiter.join((section, token, value)), file=stdout)


def _emit_json(
    summary_rows: List[Tuple[str, str, int]],
    frequency_rows: List[Tuple[str, str, int]],
    metadata: Dict[str, object] | None,
    stdout: TextIO,
) -> None:
    import json

    summary = [
        {SCHEMA_FIELDS[0]: section, SCHEMA_FIELDS[1]: token, SCHEMA_FIELDS[2]: count}
        for section, token, count in summary_rows
    ]
    freqs = [
        {SCHEMA_FIELDS[0]: section, SCHEMA_FIELDS[1]: token, SCHEMA_FIELDS[2]: count}
        for section, token, count in frequency_rows
    ]

    payload: Dict[str, object] = {"summary": summary, "frequencies": freqs}
    if metadata:
        payload["metadata"] = metadata

    json.dump(payload, stdout, indent=2)
    stdout.write("\n")


def _metadata_rows(metadata: Dict[str, object]) -> List[Tuple[str, str, str]]:
    return [("meta", key, str(metadata[key])) for key in METADATA_FIELDS]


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
    metadata_values: Dict[str, object] = {
        "schema_version": SCHEMA_VERSION,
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
        "stream": bool(args.stream),
        "config_path": str(args.config) if args.config else None,
        "stopword_cache_dir": str(args.stopword_cache_dir) if args.stopword_cache_dir else None,
    }
    return {field: metadata_values[field] for field in METADATA_FIELDS}


def _describe_schema(stdout: TextIO) -> None:
    print(f"schema_version\t{SCHEMA_VERSION}", file=stdout)
    print("# data_fields", file=stdout)
    for field in SCHEMA_FIELDS:
        print(field, file=stdout)
    print("# metadata_fields", file=stdout)
    for field in METADATA_FIELDS:
        print(field, file=stdout)


def _list_stopword_presets(stdout: TextIO) -> None:
    print("preset\tcount\tsample", file=stdout)
    for name in sorted(STOPWORD_PRESETS.keys()):
        words = sorted(STOPWORD_PRESETS[name])
        sample = ", ".join(words[:5])
        print(f"{name}\t{len(words)}\t{sample}", file=stdout)


def _parse_config(argv: List[str]) -> Tuple[Path | None, List[str]]:
    config_parser = argparse.ArgumentParser(add_help=False)
    config_parser.add_argument("--config", type=Path)
    config_parser.add_argument("--no-config", action="store_true")
    known, remaining = config_parser.parse_known_args(argv)

    if known.no_config:
        return None, remaining

    env_path = os.environ.get(CONFIG_ENV_VAR)
    default_path = DEFAULT_CONFIG_PATH if DEFAULT_CONFIG_PATH.exists() else None
    chosen = known.config or (Path(env_path) if env_path else None) or default_path

    return chosen, remaining


def _coerce_config_defaults(raw_defaults: Dict[str, object]) -> Dict[str, object]:
    coerced: Dict[str, object] = {}

    def listify(value: object) -> list:
        if value is None:
            return []
        if isinstance(value, list):
            return value
        return [value]

    coercers = {
        "input_file": Path,
        "output_file": Path,
        "stopword_file": lambda value: [Path(v) for v in listify(value)],
        "stopword_dir": lambda value: [Path(v) for v in listify(value)],
        "stopword_url": listify,
        "stopword": listify,
        "stopword_preset": listify,
        "stopword_cache_dir": Path,
    }

    for key, value in raw_defaults.items():
        if key in coercers:
            coerced[key] = coercers[key](value)
        else:
            coerced[key] = value

    return coerced


def _load_config_defaults(path: Path | None, warnings: List[str]) -> Dict[str, object]:
    if path is None:
        return {}

    if not path.exists():
        warnings.append(f"Config file '{path}' not found; ignoring defaults.")
        return {}

    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - defensive
        warnings.append(f"Failed to parse config file '{path}': {exc}")
        return {}

    defaults = data.get("defaults", {}) if isinstance(data, dict) else {}
    if not isinstance(defaults, dict):
        warnings.append("Config file defaults must be a table/dictionary; ignoring.")
        return {}

    return _coerce_config_defaults(defaults)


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

    config_path, remaining = _parse_config(argv)
    config_warnings: List[str] = []
    config_defaults = _load_config_defaults(config_path, config_warnings)

    parser = build_parser()
    parser.set_defaults(**config_defaults)
    if config_path:
        parser.set_defaults(config=config_path)

    args = parser.parse_args(remaining)

    if args.describe_schema:
        _describe_schema(stdout)
        return
    if args.list_stopword_presets:
        _list_stopword_presets(stdout)
        return

    if args.top is not None and args.top <= 0:
        raise SystemExit("--top must be a positive integer")
    if args.ngrams <= 0:
        raise SystemExit("--ngrams must be a positive integer")

    output_stream = stdout
    file_handle: TextIO | None = None
    if args.output_file:
        file_handle = args.output_file.open("w", encoding="utf-8")
        output_stream = file_handle

    try:
        text_stream: TextIO | None = None
        if args.stream:
            text_stream, text_source = _load_stream(args, stdin)
        else:
            text, text_source = _load_text(args, stdin)
            text_stream = None
        stopwords, stopword_warnings, stopword_sources = _collect_stopwords(args)
        if not args.quiet:
            for warning in [*config_warnings, *stopword_warnings]:
                print(f"warning: {warning}", file=stderr)

        if args.stream:
            raw_frequencies = _compute_streaming_frequencies(text_stream, args, stopwords)
        else:
            raw_frequencies = _compute_frequencies(text, args, stopwords)
        frequencies = _sorted_frequencies(raw_frequencies)

        if args.top:
            frequencies = frequencies[: args.top]

        summary_rows: List[Tuple[str, str, int]] = []
        if args.summary:
            summary_rows = _summary_rows(raw_frequencies, args.top)

        frequency_rows = _frequency_rows(frequencies)
        metadata = None
        if args.include_metadata:
            metadata = _build_metadata(args, stopwords, stopword_sources, text_source, raw_frequencies)
            if args.output == "text" and not args.quiet:
                print(
                    "warning: metadata is only attached to JSON/CSV/TSV outputs; text output will omit it",
                    file=stderr,
                )

        if args.verbose and metadata:
            print(f"metadata: {metadata}", file=stderr)

        if args.output == "json":
            _emit_json(
                summary_rows, frequency_rows, metadata if args.include_metadata else None, output_stream
            )
        elif args.output in {"csv", "tsv"}:
            delimiter = "," if args.output == "csv" else "\t"
            table_rows: List[Tuple[str, str, str]] = []
            if metadata and args.include_metadata:
                table_rows.extend(_metadata_rows(metadata))
            table_rows.extend(_format_summary_rows(summary_rows))
            table_rows.extend(_format_frequency_rows(frequency_rows))
            _emit_table(table_rows, output_stream, delimiter)
        else:
            if args.summary:
                _print_summary(raw_frequencies, args.top, output_stream)
            for word, count in frequencies:
                print(f"{word}\t{count}", file=output_stream)
    finally:
        if file_handle:
            file_handle.close()
        if args.stream and text_stream not in {None, stdin}:
            text_stream.close()


def main() -> None:
    """Console script entry point."""

    run(sys.argv[1:])
