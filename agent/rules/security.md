---
paths:
  - "**/auth/**"
  - "**/middleware/**"
  - "**/api/**"
  - "**/routes/**"
  - "**/controllers/**"
  - "**/*.tf"
  - "**/Dockerfile*"
  - "**/.github/workflows/**"
  - "**/docker-compose*.y*ml"
  - "**/ansible/**"
  - "**/playbooks/**"
---

# Security Rules

IMPORTANT: Apply these checks when modifying security-sensitive code.

Control-plane and WAN bind checks (kube-apiserver, kubelet, SSH, IPMI,
dashboards) are **system-security** (always on). Scraped CISA KEV / NVD /
GainSec review is **cve-catalog**.

## Input Validation
- Validate and sanitize all external input at system boundaries
- Use schema validation (Valibot, Zod, Joi) — never trust client-side validation alone
- Constrain string lengths to prevent payload-size attacks
- Reject unexpected fields rather than silently ignoring them

## XSS Prevention
- Never render raw HTML without DOMPurify sanitization first
- Use `sanitizeUrl()` from `@braintree/sanitize-url` for all dynamic URLs
- Sanitize content before inserting into DOM via refs

## Authentication & Authorization
- Never hardcode credentials, tokens, or API keys — use environment variables
- Validate JWT tokens server-side, never trust client-decoded claims
- Check authorization on every endpoint, not just at the route level

## Infrastructure Security
- Run `semgrep --config=auto` on auth/API code changes
- Run `tfsec` and `checkov` on Terraform changes
- Run `hadolint` on Dockerfile changes
- Run `trivy fs` for dependency vulnerability scanning
- Run `gitleaks detect` before commits touching sensitive directories

## Common Vulnerabilities
- Refresh/read the CWE catalog (`cve-catalog` skill) before writing or reviewing
- No shell injection: use parameterized commands, never string-interpolate user input into shell
- No SQL/NoSQL injection: use parameterized queries or ODM methods
- No path traversal: validate file paths against an allowlist, reject `..` sequences
- No SSRF: validate and allowlist outbound URLs
