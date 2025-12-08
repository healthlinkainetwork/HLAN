# HLAN

Starter scaffold for the HLAN project.

## Project layout
- `src/hlan/`: Python package code.
  - `core.py`: text summary helper built on the analyzers.
- `text.py`: text normalization, tokenization, stopword filtering (including loaders for files/directories with warnings), lightweight stemming/lemmatization, and word/n-gram frequency helpers.
- `tests/`: automated tests using pytest.
- `docs/`: project documentation and planning notes.
  - `core.py`: simple example function to ensure the toolchain works.
- `tests/`: automated tests using pytest.
- `docs/`: place project documentation and planning notes here.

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
   ```bash
   pip install -e .[dev]
   ```
3. **Run the test suite to verify the setup**
   ```bash
   pytest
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
- `fetch_stopwords(urls, warnings=None)`: fetch newline-delimited stopword lists from URLs (e.g., internal mirrors).
- `word_frequencies(text, stopwords=None, stemmer=None, lemmatizer=None)`: token frequency counts with optional stopword removal and stemming/lemmatization.
- `ngram_frequencies(text, n, stopwords=None, stemmer=None, lemmatizer=None)`: generate n-gram counts after optional stopword filtering and stemming/lemmatization.
- `summarize_text(text, top=N, stopwords=None, stemmer=None, lemmatizer=None)`: quick counts of total, unique, and top tokens.
- CLI: `hlan-text` console script for quick frequency checks, summaries, n-grams, stemming/lemmatization, stopword management (presets, URLs, files/dirs), quiet/verbose control, and multiple output formats (text, TSV/CSV, JSON with optional metadata).
- `word_frequencies(text, stopwords=None, stemmer=None, lemmatizer=None)`: token frequency counts with optional stopword removal and stemming/lemmatization.
- `ngram_frequencies(text, n, stopwords=None, stemmer=None, lemmatizer=None)`: generate n-gram counts after optional stopword filtering and stemming/lemmatization.
- `summarize_text(text, top=N, stopwords=None, stemmer=None, lemmatizer=None)`: quick counts of total, unique, and top tokens.
- CLI: `hlan-text` console script for quick frequency checks, summaries, n-grams, stemming/lemmatization, stopword management, and multiple output formats (text, TSV/CSV, JSON with optional metadata).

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
```

## Next steps
- Add optional caching for fetched stopword URLs and document refresh guidance.
- Explore TF/IDF-style weighting or normalization for frequencies alongside the raw counts.
- Provide configuration files or environment variable support to reuse complex CLI option sets.
- Profile and optimize n-gram generation for larger corpora beyond the sample benchmark.
- Add language-aware stopword/lemmatization hooks while keeping the dependency footprint low.
```

## Next steps
- Explore configurable stopword presets and downloadable lists for common domains.
- Add schema docs and stricter validation for JSON/CSV/TSV outputs (field types, ordering guarantees).
- Expand lemmatization coverage with more irregulars while keeping dependencies minimal.
- Introduce optional quiet/verbose flags to manage warning visibility in scripts.
- Add performance benchmarks for tokenization/analysis on larger corpora to guide future optimizations.
## Next steps
- Replace the placeholder `hello` helper with real functionality.
- Add documentation in `docs/` describing goals, architecture, and requirements.
- Set up continuous integration once the project scope is clearer.
