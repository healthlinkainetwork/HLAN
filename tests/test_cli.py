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
