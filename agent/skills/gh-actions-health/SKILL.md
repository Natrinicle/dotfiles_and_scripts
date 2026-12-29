---
name: gh-actions-health
description: Use when GitHub Actions workflows are failing, hanging, queued, or burning minutes — not for commit-message/style mining (use github-scanner)
---

# GitHub Actions health

Read-only `gh` / `gh api`. Do not rerun, cancel, or edit workflows unless the user names that action.

## Recent failures

```bash
# current repo
gh run list --limit 20
gh run list --status failure --limit 10

# named repo
gh run list -R OWNER/REPO --limit 20
```

Failed run logs (still read):

```bash
gh run view RUN_ID --log-failed
```

Long-running:

```bash
gh run list --status in_progress --limit 20
```

## Org / billing / rate (when scoped)

```bash
gh api rate_limit
gh api user
# org runners (needs admin):
gh api orgs/ORG/actions/runners
```

Artifact of a run:

```bash
gh run view RUN_ID --json name,conclusion,url,databaseId
gh run download RUN_ID -n ARTIFACT_NAME -D /tmp/gh-artifact  # download is read of CI output; ok
```

CI gotchas already seen: `gitleaks protect --staged` is a **no-op in CI** — use `gitleaks detect`. Shallow fetch + hadolint install fail for missing packages. When the failure is secret scanning, use the repo `.gitleaks.toml` and `gitleaks detect`.

## Score

Latest default-branch workflow green → 2. Red on main → 0. Flake / long queue → 1.

Do not use this skill for writing-style harvest; that is `github-scanner`.
