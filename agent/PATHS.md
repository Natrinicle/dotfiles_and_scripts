# Path conventions

Skills use placeholders so Claude Code and Grok can share the same pack.

| Placeholder | Meaning | Typical values |
|-------------|---------|----------------|
| `{AGENT_HOME}` | Agent config root | `~/.claude`, `~/.grok` |
| `{AGENT_RULES}` | Rules directory | `{AGENT_HOME}/rules` |
| `{AGENT_SKILLS}` | Skills directory | `{AGENT_HOME}/skills` |
| `{AGENT_AGENTS}` | Persona / subagent prompts | `{AGENT_HOME}/agents` |
| `{AGENT_RESOURCES}` | Shared checklists / standards | `{AGENT_HOME}/resources` |
| `{AGENT_HOOKS}` | Hooks directory (scripts, incl. `sync-from-claude.sh` and `inject-global-memory.sh`) | `{AGENT_HOME}/hooks` (see `agent/hooks/README.md`) |
| `{AGENT_SETTINGS}` | Host settings | `settings.json` / `config.toml` |
| `{MEMORY_ROOT}` | Global memory | `{AGENT_HOME}/memory` (often one symlinked tree) |
| `{PROJECT_MEMORY}` | Per-project memory | under the host's projects tree |

## Helper scripts

Install repo `bin/` to **`~/.local/bin`** (on `PATH`) and repo `lib/` to **`~/.local/lib`** (helpers, off PATH). Skills and agents should call bare commands such as `adf-ocr`, `morning-data-gather`, `speakr-api`, `rperks-activate`, `find-patch-queue`, `gpg-git-commit`, `zulip-fetch`, `harness-rg`, `screenshot-window`, `ephemeral-display`, `signal-backup-v2`, `kpxc-browser`, `kpxc-clip`, never a vendor-specific scripts directory. Signed git commits use `gpg-git-commit` (rule `prefer-helper-scripts`). Zulip JSON reads use `zulip-fetch` (same rule; GET only; never print cookies). Agent-home plus general pack search uses `harness-rg` (one `rg`; `--self-test` is offline). Window screenshots: `screenshot-window` (KWin CaptureWindow, `/tmp/agent-screenshots`, no activate). Agent-only nested Plasma / isolated Chromium: `ephemeral-display` (`run` always tears down). Signal Android backup-v2 snapshots: `signal-backup-v2` (AEP file, no key print; media stays on device until named). KeePassXC logins: `kpxc-browser` (own KeePassXC-Browser association, raw-JSON socket, CDP fill keeps the password in-process; never prints secrets); fallback `kpxc-clip` (kdialog master password, clipboard auto-clear). Rule `keepassxc-credentials`.
