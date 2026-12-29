---
paths:
  - "**/*.sh"
  - "**/*.bash"
  - "**/*.zsh"
  - "**/pre-commit/*"
---

# Shell Script Rules

- If **pre-commit-gate** applies, that run is the first lint. Then:
- Run `shellcheck <file>` then `shfmt -w <file>` after modifications unless the repo pre-commit already ran those hooks on this file
- Always use `set -euo pipefail` at the top of scripts
- Quote all variable expansions: `"$var"` not `$var`
- Use `[[ ]]` instead of `[ ]` for conditionals in bash/zsh
- Never use `eval` with user-supplied input
- Prefer `$(command)` over backticks for command substitution
