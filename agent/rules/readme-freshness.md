---
paths:
  - "**/toolkit.yaml"
  - "**/TOOLKIT.md"
  - "**/install.sh"
  - "**/dotfiles*/**"
  - "**/shell/bash*"
  - "**/bash_aliases.d/**"
---

# README Freshness for Shareable Packages

After changing content in a **shareable package** repository (agent toolkits,
dotfiles packs, installable script collections), keep `README.md` accurate in
the **same change set**.

## What counts as a shareable package

Any of:

- Repo contains `toolkit.yaml` or `TOOLKIT.md`
- Repo is explicitly a portable pack (dotfiles, scripts, Claude/Grok toolkit)
- User is packaging for install from a directory or zip

## Required checks (after edits, before commit)

1. **Layout** — Does README's "What's where" match actual directories/files?
2. **Install** — Do install steps still work with new paths or scripts?
3. **Benefits** — Still true, or does the pack scope need rewording?
4. **Sanitization / placeholders** — New placeholders documented?
5. **Exclusions** — If something was dropped for privacy, README says so?

## Rules

- Prefer updating README in the same commit as the content change.
- Do not claim features or files that are not in the tree.
- If only internal comments change, a README bump is optional; if public
  surface (paths, install, behavior) changes, README update is mandatory.
- For multi-package monorepos, update the nearest package README (and root
  README if it indexes packages).

## Anti-pattern

Shipping a polished tree with a stale README that still describes the previous
layout or install flow.
