# HLAN

Starter scaffold for the HLAN project.

## Project layout
- `src/hlan/`: Python package code.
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

## Next steps
- Replace the placeholder `hello` helper with real functionality.
- Add documentation in `docs/` describing goals, architecture, and requirements.
- Set up continuous integration once the project scope is clearer.
