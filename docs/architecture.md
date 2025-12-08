# HLAN architecture notes

## Goals
- Provide small, composable utilities for text normalization, tokenization, and frequency analysis.
- Keep dependencies minimal until a clearer roadmap emerges.
- Pair each feature with tests to keep the project safe to evolve.

## Current layout
- `src/hlan/text.py`: normalization, tokenization, stopword filtering, stopword loaders with warnings, preset/URL stopword fetching (including domain presets) with caching support, heuristic stemming/lemmatization, streaming-friendly frequency helpers, and word/n-gram frequency helpers.
- `src/hlan/core.py`: text summary wrapper built on the analyzers with stopword, stemming, and lemmatization support.
- `src/hlan/cli.py`: console entry point for word, n-gram, and summary analysis with stopword controls (presets, files/dirs, URLs + caching), stemming/lemmatization, quiet/verbose toggles, metadata-aware structured outputs (schema-enforced), schema description/listing helpers, config-driven defaults, streaming mode, output-to-file support, and multiple output formats.
- `tests/`: pytest suites validating helpers and CLI behaviors.
- `.github/workflows/tests.yml`: CI installs dependencies with a pip download cache and runs pytest.

## CI guidance (restricted networks)
- Prefer caching/pinning wheels for `pytest`, `setuptools`, and any future dependencies. GitHub Actions cache keys can incorporate the Python version and a hash of `pyproject.toml` to keep caches fresh when dependencies change (now enabled in the workflow).
- If mirrors are available, point `pip` to them via environment variables before the install step in CI. This can reduce flakiness when outbound access is limited.
- Consider publishing pre-built wheels to an internal index for fully offline runners.

## Next steps
1. Document schema/version compatibility expectations for downstream parsers now that metadata fields have grown (schema v1.1).
2. Harden stopword downloads with optional checksum/ETag validation to keep caches trustworthy.
3. Provide richer config examples and validation feedback (e.g., unknown keys, type hints) to prevent subtle misconfiguration.
