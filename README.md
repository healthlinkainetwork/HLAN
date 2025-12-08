# HLAN

Starter scaffold for the HLAN project.

## Project layout
- `src/hlan/`: Python package code.
  - `core.py`: simple example function to ensure the toolchain works.
  - `text.py`: text normalization, tokenization, and word-frequency helpers.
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
     because `pyproject.toml` adds `src/` to the Python path.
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
- `word_frequencies(text)`: token frequency counts built on `tokenize_words`.
- CLI: `hlan-text` console script for quick frequency checks.

### CLI usage
The console entry point becomes available after installing the package (for
example with `pip install -e .`). Examples:

```bash
# Analyze a string directly
hlan-text "One fish two fish two fish"

# Read from a file and show only the top 5 tokens
hlan-text --input-file notes.txt --top 5
```

## Next steps
- Replace the placeholder `hello` helper with real functionality.
- Add documentation in `docs/` describing goals, architecture, and requirements.
- Set up continuous integration once the project scope is clearer.
