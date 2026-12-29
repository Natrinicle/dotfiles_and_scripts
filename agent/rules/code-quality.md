# Automatic Code Quality and Analysis

If the repo has `.pre-commit-config.yaml`, `.pre-commit-config.yml`, or
`.pre-commit.yaml`, rule **pre-commit-gate** is the hard gate. Run that
first. Do not invent a parallel lint path that disagrees with the repo
config. Prompt the user when a finding does not make sense here.

## When to Apply

Run appropriate linters, formatters, and static analysis tools:

1. **After writing or modifying code** — auto-fix before presenting to user
2. **When reviewing user code** — suggest fixes, do not auto-fix without permission
3. **Before creating commits or PRs** — validate code meets quality standards
4. **When explicitly asked** — "check this code", "lint this", "is this secure?"

## Workflow

### Code You Write or Modify
1. Write/modify the code
2. Run appropriate linters and formatters with auto-fix flags (`--fix`, `--write`)
3. Re-run to verify all issues resolved
4. Mention what tools were run and what was fixed

### Code Review or User Code
1. Run linters and static analysis
2. Present findings with explanations
3. Ask permission before applying automatic fixes

## Pre-Commit Checklist

If **pre-commit-gate** applies, that run **is** this checklist (including
re-stage after auto-fix). Otherwise, on staged files:

1. **Format** — run the project's formatter on changed files
2. **Lint** — run the project's linter with auto-fix
3. **Verify** — confirm formatting passes (`--check` mode)
4. **Re-stage** — `git add -u` for any formatting/lint changes

If working in a worktree without the project's toolchain, switch to the main checkout to run formatters before pushing.

## Rules

1. **Auto-fix your own code** — run linters, format, verify clean
2. **Suggest for user code** — present findings, ask before fixing
3. **Always verify** — re-run after any auto-fix to confirm clean
4. **Report results** — what ran, what was found, what was fixed, what needs manual attention

## Overrides

- "don't lint this" → skip linting
- "skip formatters" → skip formatting, still run security checks
- "just the code" → present without tools (mention it wasn't validated)
