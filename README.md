# HLAN

Starter scaffold for the HLAN project.

## Project layout
- `src/hlan/`: Python package code.
  - `core.py`: text summary helper built on the analyzers.
- `text.py`: text normalization, tokenization, stopword filtering (including loaders for files/directories with warnings), lightweight stemming/lemmatization, and word/n-gram frequency helpers.
- `tests/`: automated tests using pytest.
- `docs/`: project documentation and planning notes.

## Getting started (step-by-step)
1. **Create a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. **Install development tools**
   - Preferred (requires internet for dependencies):
     ```bash
     pip install -e .[dev]
     ```
   - If network access is restricted, ensure `setuptools` and `pytest` are available
     in the environment before running tests (for example, by installing from a
     local mirror). With pytest available, you can still run from the repo root
     because `pyproject.toml` adds `src/` to the Python path. See the notes in
     `docs/architecture.md` for future CI expectations.
3. **Run the test suite to verify the setup**
   ```bash
   python -m pytest
   ```
4. **Begin development**
   - Add modules under `src/hlan/`.
   - Add corresponding tests under `tests/`.
   - Update `pyproject.toml` dependencies as needed.

## Current utilities
- `normalize_whitespace(text)`: collapse whitespace to single spaces and trim.
- `tokenize_words(text)`: lowercase tokenization that preserves contractions.
- `filter_stopwords(tokens, stopwords)`: remove stopwords from a token list.
- `load_stopwords(paths, warnings=None)`: read newline-delimited stopword lists from files or directories (with warnings for missing or empty files).
- `load_stopword_presets(names, warnings=None)`: pull built-in presets (`minimal`, `extended`, `tech`, `finance`, `healthcare`) and aggregate them with optional warnings for unknown names.
- `fetch_stopwords(urls, warnings=None, cache_dir=None, refresh_cache=False)`: fetch newline-delimited stopword lists from URLs (e.g., internal mirrors) with optional caching and refresh controls.
- `word_frequencies(text, stopwords=None, stemmer=None, lemmatizer=None)`: token frequency counts with optional stopword removal and stemming/lemmatization.
- `ngram_frequencies(text, n, stopwords=None, stemmer=None, lemmatizer=None)`: generate n-gram counts after optional stopword filtering and stemming/lemmatization.
- `stream_frequencies(lines, n=1, stopwords=None, stemmer=None, lemmatizer=None)`: streaming-friendly frequency counts without loading entire texts into memory.
- `summarize_text(text, top=N, stopwords=None, stemmer=None, lemmatizer=None)`: quick counts of total, unique, and top tokens.
- CLI: `hlan-text` console script for quick frequency checks, summaries, n-grams, stemming/lemmatization, stopword management (presets, URLs, files/dirs, URLs with caching), quiet/verbose control, schema-aware structured outputs (text, TSV/CSV, JSON with optional metadata), stopword preset listing, schema descriptions, optional output-to-file support, streaming mode, and config-driven defaults.

### CLI usage
The console entry point becomes available after installing the package (for
example with `pip install -e .`). Examples:

```bash
# Analyze a string directly
hlan-text "One fish two fish two fish"

# Read from a file, strip common stopwords, and show only the top 5 tokens
hlan-text --input-file notes.txt --use-default-stopwords --top 5

# Show a short summary before the ordered frequencies
hlan-text --summary "red fish blue fish"

# Generate trigram frequencies while skipping stopwords
hlan-text --ngrams 3 --stopword and --stopword the "a quick test phrase"

# Load stopwords from files/directories and stem variants together
hlan-text --stopword-file config/stopwords.txt --stopword-dir config/lists --stem "Walking walked walks"

# Cache stopwords downloaded from URLs and force a refresh when needed
hlan-text --stopword-url https://example.com/stop.txt --stopword-cache-dir .cache/stopwords --refresh-stopword-cache "alpha beta"

# Process a large file in streaming mode to keep memory steady
hlan-text --stream --input-file ./data/large.txt --stopword-preset minimal --summary

# Provide defaults via a TOML config file or the HLAN_CONFIG env var
# config.toml:
# [defaults]
# stopword_preset = ["tech"]
# summary = true
hlan-text --config ./config.toml "API service architecture services"

# Produce machine-readable output with metadata
hlan-text --output json --include-metadata --summary --use-default-stopwords "alpha beta beta"

# Apply lemmatization after stemming and emit tabular TSV
hlan-text --stem --lemmatize --output tsv "men and women running"

# Skip domain-specific stopwords with built-in presets and export metadata
hlan-text --stopword-preset tech --output json --include-metadata "API service architecture services"

# Inspect schema and presets without analyzing text
hlan-text --describe-schema
hlan-text --list-stopword-presets

# Write results to a file instead of stdout
hlan-text --output tsv --output-file results.tsv --summary "alpha beta beta"
```

Config defaults load from (in order): `--config`, the `HLAN_CONFIG` environment variable, or `~/.config/hlan/config.toml` when present.

## Next steps
- Expand schema/versioning docs with backward-compatibility guidance for downstream consumers.
- Add preset download validation (e.g., checksums or ETags) to harden cached stopword updates.
- Offer richer config-file samples (per-environment defaults) and error surfacing for malformed settings.
