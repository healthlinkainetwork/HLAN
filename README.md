# HLAN

Starter scaffold for the HLAN project.

## Project layout
- `src/hlan/`: Python package code.
  - `core.py`: text summary helper built on the analyzers.
  - `text.py`: text normalization, tokenization, stopword filtering, n-gram and word-frequency helpers.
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
- `word_frequencies(text, stopwords=None)`: token frequency counts built on `tokenize_words` with optional stopword removal.
- `ngram_frequencies(text, n, stopwords=None)`: generate n-gram counts after optional stopword filtering.
- `summarize_text(text, top=N, stopwords=None)`: quick counts of total, unique, and top tokens.
- CLI: `hlan-text` console script for quick frequency checks, summaries, and n-grams.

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
```

## Next steps
- Add richer analysis (e.g., configurable stopword lists on disk, stemming, or lemmatization) while keeping dependencies lean.
- Document emerging requirements in `docs/` as features land.
- Monitor the new CI workflow and adjust dependency guidance if network restrictions change.
