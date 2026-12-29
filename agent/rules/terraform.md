---
paths:
  - "**/*.tf"
  - "**/*.tfvars"
  - "**/terraform-*/**"
  - "**/tf-*/**"
  - "**/tofu-*/**"
---

# OpenTofu / Terraform Rules

<!-- This project uses OpenTofu (tofu) as the primary IaC tool. Prefer tofu commands over terraform. -->

- Prefer `tofu` commands; fall back to `terraform` if tofu is not available
- Always run `tofu fmt` and `tofu validate` after modifications (handled by PostToolUse hook)
- Run `tflint` for linting, `tfsec` and `checkov` for security scanning
- IMPORTANT: Never hardcode secrets, account IDs, or credentials in .tf files — use variables or data sources
- Use `tofu plan` output to verify changes before suggesting `apply`
- For plan analysis: use `tofu show -json tfplan` for structured JSON output, not raw text
- For modules: validate input variables have descriptions and type constraints
- Prefer `for_each` over `count` for resources that need stable addressing
- IMPORTANT: Never run `tofu apply`, `tofu destroy`, or `tofu state rm` directly — these are blocked by hook. Suggest the user run them with `!` prefix
- Use `moved` blocks for refactoring instead of `state mv` when possible
