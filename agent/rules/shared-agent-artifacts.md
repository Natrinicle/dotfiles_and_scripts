# Shared agent artifacts (Claude Code ↔ Grok)

One tree serves both harnesses. Canonical home is `~/.claude`; `~/.grok`
links into it.

| Artifact | Write here | Grok sees it via |
|---|---|---|
| Rules | `~/.claude/rules/` | `~/.grok/rules` dir link |
| Skills | `~/.claude/skills/<name>/` | `~/.grok/skills/<name>` per-skill link |
| Commands / agents / scripts | `~/.claude/{commands,agents,scripts}/` | dir links |
| Memory index | `~/.claude/memory/` | `~/.grok/memory` dir link |
| Global instructions | `~/.claude/CLAUDE.md` | `~/.grok/CLAUDE.md` link |
| Hooks | `~/.claude/settings.json` + `~/.claude/hooks/` | `[compat.claude] hooks = true` |

- Never create a real file or dir under `~/.grok/{rules,skills,commands,agents,scripts,memory}`.
  `sync-from-claude.sh` (SessionStart, both harnesses) links new Claude
  skills into Grok and adopts a native Grok skill dir into `~/.claude/skills`.
- Durable facts go to MemPalace first (rule `prefer-mempalace`), not either tree.
- Hooks that must run in only one harness branch on `GROK_HOOK_EVENT`
  (set by Grok) / `CLAUDECODE` (set by Claude Code).
- Harness-specific, **not** shared: `~/.grok/AGENTS.md` (model pins, routing),
  `~/.grok/config.toml` vs `~/.claude/settings.json`, `~/.grok/hooks/*.json`,
  plugin installs, and the claude.ai cloud bucket `~/.claude/skills/synced`.
- Never write `echo foo->bar` unquoted near these links: `>` redirects through
  the symlink into the shared file (overwrote CLAUDE.md once, 2026-12-04).

Pack copy still follows rule `skill-toolkit-sync`.
