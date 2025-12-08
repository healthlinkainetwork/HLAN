# HLAN architecture notes

## Goals
- Provide small, composable utilities for text normalization, tokenization, and frequency analysis.
- Keep dependencies minimal until a clearer roadmap emerges.
- Pair each feature with tests to keep the project safe to evolve.

## Current layout
- `src/hlan/text.py`: normalization, tokenization, and frequency helpers.
- `src/hlan/core.py`: legacy placeholder kept for now; replace as features land.
- `tests/`: pytest suites validating helpers.

## Next steps
1. Add CLI entry point that exposes the text utilities for quick experiments.
2. Expand analyzers (e.g., n-gram extraction, simple sentiment baselines) while keeping dependencies lean.
3. Wire continuous integration to run tests once network access for dependencies is available.
4. Replace the `hello` placeholder with meaningful functionality or remove it once the CLI ships.
