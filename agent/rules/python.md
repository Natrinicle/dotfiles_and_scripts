---
paths:
  - "**/*.py"
  - "**/requirements*.txt"
  - "**/pyproject.toml"
  - "**/setup.py"
  - "**/setup.cfg"
---

# Python Rules

- If **pre-commit-gate** applies, that run is the first lint. Then:
- Run `ruff check --fix <file> && ruff format <file>` after modifications unless the repo pre-commit already ran those hooks on this file
- Run `pyright` for type checking when available
- Use type hints for function signatures
- Prefer `pathlib.Path` over string path manipulation for file operations
- Use `subprocess.run()` with list args instead of shell=True — never pass unsanitized input to shell commands
- For dependencies: pin versions in requirements.txt, use ranges in pyproject.toml
