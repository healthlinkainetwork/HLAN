"""CLI tests."""

from __future__ import annotations

import io
import json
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


def test_cli_supports_stopword_presets_and_urls(tmp_path: Path):
    url_file = tmp_path / "url_stopwords.txt"
    url_file.write_text("alpha", encoding="utf-8")
    stdout = io.StringIO()
    cli.run(
        [
            "--stopword-preset",
            "minimal",
            "--stopword-url",
            url_file.as_uri(),
            "--include-metadata",
            "--output",
            "json",
            "Alpha and beta",  # alpha removed via url file; and removed via preset
        ],
        stdout=stdout,
    )

    payload = json.loads(stdout.getvalue())
    frequencies = payload["frequencies"]
    assert frequencies == [{"section": "frequency", "token": "beta", "count": 1}]
    assert "preset:minimal" in payload["metadata"]["stopword_sources"]
    assert any(str(url_file) in source for source in payload["metadata"]["stopword_sources"])


def test_cli_quiet_suppresses_stopword_warnings(tmp_path: Path):
    missing = tmp_path / "missing.txt"
    stdout = io.StringIO()
    stderr = io.StringIO()

    cli.run(
        ["--quiet", "--stopword-file", str(missing), "alpha"],
        stdout=stdout,
        stderr=stderr,
    )

    assert stderr.getvalue() == ""


def test_cli_verbose_emits_metadata_to_stderr(tmp_path: Path):
    stopword_file = tmp_path / "stop.txt"
    stopword_file.write_text("and", encoding="utf-8")
    stdout = io.StringIO()
    stderr = io.StringIO()

    cli.run(
        [
            "--verbose",
            "--include-metadata",
            "--stopword-file",
            str(stopword_file),
            "--output",
            "json",
            "one and two",
        ],
        stdout=stdout,
        stderr=stderr,
    )

    assert "metadata" in stderr.getvalue().lower()
    assert "stopword_sources" in stderr.getvalue()


def test_cli_structured_outputs_follow_schema():
    stdout_json = io.StringIO()
    cli.run(["--summary", "--include-metadata", "--output", "json", "hi hi"], stdout=stdout_json)
    payload = stdout_json.getvalue()
    assert "\"summary\"" in payload
    assert "\"frequencies\"" in payload
    assert "\"metadata\"" in payload

    stdout_csv = io.StringIO()
    cli.run(["--summary", "--include-metadata", "--output", "csv", "hi hi"], stdout=stdout_csv)
    csv_lines = stdout_csv.getvalue().strip().splitlines()
    assert csv_lines[0] == "section,token,count"
    assert any(line.startswith("meta,input") for line in csv_lines)
    assert any(line.startswith("summary,total") for line in csv_lines)


def test_cli_structured_schema_and_metadata_order():
    stdout_json = io.StringIO()
    cli.run(
        ["--summary", "--include-metadata", "--output", "json", "alpha beta beta"], stdout=stdout_json
    )
    payload = json.loads(stdout_json.getvalue())

    assert list(payload.keys()) == ["summary", "frequencies", "metadata"]
    assert all(list(row.keys()) == list(cli.SCHEMA_FIELDS) for row in payload["summary"])
    assert all(list(row.keys()) == list(cli.SCHEMA_FIELDS) for row in payload["frequencies"])
    assert list(payload["metadata"].keys()) == list(cli.METADATA_FIELDS)

    stdout_csv = io.StringIO()
    cli.run(["--include-metadata", "--output", "csv", "alpha alpha"], stdout=stdout_csv)
    csv_lines = stdout_csv.getvalue().strip().splitlines()
    header = csv_lines[0]
    meta_keys = [line.split(",")[1] for line in csv_lines[1 : 1 + len(cli.METADATA_FIELDS)]]

    assert header == ",".join(cli.SCHEMA_FIELDS)
    assert meta_keys == list(cli.METADATA_FIELDS)


def test_cli_describes_schema():
    stdout = io.StringIO()

    cli.run(["--describe-schema"], stdout=stdout)

    lines = stdout.getvalue().strip().splitlines()
    assert lines[0].startswith("schema_version\t")
    assert "# data_fields" in lines
    assert "# metadata_fields" in lines
    assert lines[-1] == cli.METADATA_FIELDS[-1]


def test_cli_lists_stopword_presets():
    stdout = io.StringIO()

    cli.run(["--list-stopword-presets"], stdout=stdout)

    lines = stdout.getvalue().strip().splitlines()
    assert lines[0] == "preset\tcount\tsample"
    preset_names = [line.split("\t")[0] for line in lines[1:]]
    assert "minimal" in preset_names and "tech" in preset_names and "finance" in preset_names


def test_cli_writes_to_output_file(tmp_path: Path):
    output_file = tmp_path / "frequencies.tsv"

    cli.run(["--output", "tsv", "--output-file", str(output_file), "alpha beta beta"], stdout=io.StringIO())

    content = output_file.read_text(encoding="utf-8").strip().splitlines()
    assert content[0] == "section\ttoken\tcount"
    assert any(line.startswith("frequency\tbeta\t2") for line in content)


def test_cli_domain_stopword_presets():
    stdout = io.StringIO()
    cli.run(["--stopword-preset", "tech", "API service architecture services"], stdout=stdout)

    assert stdout.getvalue().strip() == "architecture\t1"


def test_cli_verbose_emits_warnings_and_metadata(tmp_path: Path):
    missing = tmp_path / "missing.txt"
    stdout = io.StringIO()
    stderr = io.StringIO()

    cli.run(
        [
            "--verbose",
            "--include-metadata",
            "--stopword-file",
            str(missing),
            "--output",
            "json",
            "alpha beta",
        ],
        stdout=stdout,
        stderr=stderr,
    )

    stderr_val = stderr.getvalue().lower()
    assert "warning:" in stderr_val
    assert "metadata" in stderr_val


def test_cli_loads_defaults_from_config(tmp_path: Path):
    config = tmp_path / "config.toml"
    cache_dir = tmp_path / "cache"
    config.write_text(
        """
[defaults]
summary = true
quiet = true
stopword = ["skip"]
stopword_cache_dir = "{cache}"
""".format(cache=cache_dir),
        encoding="utf-8",
    )

    stdout = io.StringIO()
    cli.run(["--config", str(config), "keep skip"], stdout=stdout)

    lines = stdout.getvalue().strip().splitlines()
    assert lines[0] == "# Summary"
    assert any(line.startswith("keep\t1") for line in lines)


def test_cli_config_env_fallback(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    config = tmp_path / "env-config.toml"
    config.write_text("[defaults]\nstopword = [\"omit\"]\n", encoding="utf-8")
    monkeypatch.setenv(cli.CONFIG_ENV_VAR, str(config))

    stdout = io.StringIO()
    cli.run(["omit keep"], stdout=stdout)

    assert "omit" not in stdout.getvalue()


def test_cli_stopword_cache_options_pass_through(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    captured: dict[str, object] = {}

    def fake_fetch(urls, warnings=None, cache_dir=None, refresh_cache=False):  # noqa: ANN001
        captured["cache_dir"] = cache_dir
        captured["refresh_cache"] = refresh_cache
        return set()

    monkeypatch.setattr(cli, "fetch_stopwords", fake_fetch)

    cli.run(
        [
            "--stopword-url",
            "http://example.com/words.txt",
            "--stopword-cache-dir",
            str(tmp_path),
            "--refresh-stopword-cache",
            "alpha beta",
        ],
        stdout=io.StringIO(),
    )

    assert captured["cache_dir"] == tmp_path
    assert captured["refresh_cache"] is True


def test_cli_streams_input_for_large_files(tmp_path: Path):
    path = tmp_path / "text.txt"
    path.write_text("alpha beta beta\n" * 5, encoding="utf-8")

    stdout = io.StringIO()
    cli.run(["--stream", "--input-file", str(path)], stdout=stdout)

    output = stdout.getvalue().strip().splitlines()
    assert any(line == "beta\t10" for line in output)
