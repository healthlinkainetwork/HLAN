# HLAN architecture notes

## Goals
- Provide small, composable utilities for text normalization, tokenization, and frequency analysis.
- Keep dependencies minimal until a clearer roadmap emerges.
- Pair each feature with tests to keep the project safe to evolve.

## Current layout
- `src/hlan/text.py`: normalization, tokenization, stopword filtering, and word/n-gram frequency helpers.
- `src/hlan/core.py`: text summary wrapper built on the analyzers with stopword support.
- `src/hlan/cli.py`: console entry point for word, n-gram, and summary analysis with stopword controls.
- `tests/`: pytest suites validating helpers and CLI behaviors.
- `.github/workflows/tests.yml`: basic CI to install dependencies and run pytest.

## Next steps
1. Expand analyzers further (e.g., stemming/lemmatization or configurable stopword sources) while keeping dependencies lean.
2. Consider configurable output formats for the CLI (JSON/CSV) and richer summary reporting.
3. Harden CI with caching or pinned wheels once the dependency story under restricted networks is clearer.
