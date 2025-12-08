"""CLI tests."""

from __future__ import annotations

import io
from pathlib import Path

import pytest

from hlan import cli


def test_cli_reads_from_file_and_sorts_by_frequency(tmp_path: Path):
    input_file = tmp_path / "sample.txt"
    input_file.write_text("Alpha beta beta. Beta gamma gamma gamma", encoding="utf-8")

    stdout = io.StringIO()
    cli.run(["--input-file", str(input_file)], stdout=stdout)

    assert stdout.getvalue().splitlines() == [
        "beta\t3",
        "gamma\t3",
        "alpha\t1",
    ]


def test_cli_respects_top_limit():
    stdout = io.StringIO()
    cli.run(["--top", "2", "one two two three three three"], stdout=stdout)

    assert stdout.getvalue().splitlines() == ["three\t3", "two\t2"]


def test_cli_defaults_to_stdin(monkeypatch):
    stdout = io.StringIO()
    monkeypatch.setattr("sys.stdin", io.StringIO("Echo echo echo!"))

    cli.run([], stdout=stdout)

    assert stdout.getvalue().strip() == "echo\t3"


def test_cli_rejects_non_positive_top():
    with pytest.raises(SystemExit):
        cli.run(["--top", "0", "text"], stdout=io.StringIO())


def test_cli_filters_stopwords_and_supports_ngrams(monkeypatch):
    stdout = io.StringIO()
    monkeypatch.setattr("sys.stdin", io.StringIO("one and two and three"))

    cli.run(["--stopword", "and", "--ngrams", "2"], stdout=stdout)

    assert stdout.getvalue().splitlines() == ["one two\t1", "two three\t1"]


def test_cli_summary_prefixes_output(monkeypatch):
    stdout = io.StringIO()
    monkeypatch.setattr("sys.stdin", io.StringIO("red fish blue fish"))

    cli.run(["--summary", "--top", "1"], stdout=stdout)

    assert stdout.getvalue().splitlines() == [
        "# Summary",
        "total\t4",
        "unique\t3",
        "top\tfish\t2",
        "# Frequencies",
        "fish\t2",
    ]


def test_cli_rejects_non_positive_ngrams():
    with pytest.raises(SystemExit):
        cli.run(["--ngrams", "0", "sample"], stdout=io.StringIO())


def test_cli_loads_stopwords_from_files_and_directories(tmp_path: Path):
    stopword_file = tmp_path / "common.txt"
    stopword_file.write_text("alpha", encoding="utf-8")
    stopword_dir = tmp_path / "stopwords"
    stopword_dir.mkdir()
    (stopword_dir / "more.txt").write_text("beta\ngamma", encoding="utf-8")

    stdout = io.StringIO()
    cli.run(
        [
            "--stopword-file",
            str(stopword_file),
            "--stopword-dir",
            str(stopword_dir),
            "alpha beta gamma delta",
        ],
        stdout=stdout,
    )

    assert stdout.getvalue().strip() == "delta\t1"


def test_cli_emits_json(monkeypatch):
    stdout = io.StringIO()
    monkeypatch.setattr("sys.stdin", io.StringIO("hi there hi"))

    cli.run(["--summary", "--output", "json"], stdout=stdout)

    payload = stdout.getvalue().strip()
    assert "\"frequencies\"" in payload
    assert "\"summary\"" in payload


def test_cli_supports_stemming():
    stdout = io.StringIO()
    cli.run(["--stem", "walking walked walks"], stdout=stdout)

    assert stdout.getvalue().splitlines() == ["walk\t3"]


def test_cli_outputs_tabular_csv(monkeypatch):
    stdout = io.StringIO()
    monkeypatch.setattr("sys.stdin", io.StringIO("one two two"))

    cli.run(["--output", "csv"], stdout=stdout)

    lines = stdout.getvalue().strip().splitlines()
    assert lines[0] == "section,token,count"
    assert "frequency,two,2" in lines[-2:]


def test_cli_warns_about_missing_stopword_files(tmp_path: Path):
    missing = tmp_path / "missing.txt"
    stdout = io.StringIO()
    stderr = io.StringIO()

    cli.run(["--stopword-file", str(missing), "alpha beta"], stdout=stdout, stderr=stderr)

    assert "does not exist" in stderr.getvalue()
    assert "alpha" in stdout.getvalue()


def test_cli_includes_metadata_in_structured_outputs(tmp_path: Path):
    stopword_file = tmp_path / "stopwords.txt"
    stopword_file.write_text("and\n", encoding="utf-8")
    stdout = io.StringIO()

    cli.run(
        [
            "--stopword-file",
            str(stopword_file),
            "--stem",
            "--lemmatize",
            "--summary",
            "--include-metadata",
            "--output",
            "json",
            "Running men and women",
        ],
        stdout=stdout,
    )

    payload = stdout.getvalue()
    assert "\"metadata\"" in payload
    assert "\"stopword_count\"" in payload
    assert "\"lemmatize\"" in payload


def test_cli_structured_output_combines_options(tmp_path: Path):
    stopword_file = tmp_path / "stop.txt"
    stopword_file.write_text("and\n", encoding="utf-8")
    stdout = io.StringIO()

    cli.run(
        [
            "--stopword-file",
            str(stopword_file),
            "--stem",
            "--output",
            "tsv",
            "--include-metadata",
            "--ngrams",
            "2",
            "dogs and running dogs",
        ],
        stdout=stdout,
    )

    lines = stdout.getvalue().strip().splitlines()
    assert lines[0] == "section\ttoken\tcount"
    assert any(line.startswith("meta\tinput\t") for line in lines)
    assert any(line.startswith("frequency\tdog run\t1") for line in lines)
