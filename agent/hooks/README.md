# Agent hooks

Command hooks for Claude Code and Grok (`compat.claude hooks = true`).
Install copies scripts to `{AGENT_HOME}/hooks/`. Registration stays in host
`settings.json` so Grok does not double-fire a `~/.grok/hooks/` copy.

## spawn-subagent-local-pin

`PreToolUse` matcher: `spawn_subagent|Task`

Grok `[subagents.models]` matches the exact `subagent_type`. Native
explore-class names (`explore`, `code-explorer`, `local-search`, …) that omit
`model` are pinned to the host T0 local id.

Plugin ids such as `feature-dev:code-explorer` are **not** rewritten to
`ollama-gemma4`. Grok's gemma4 model entry is a 16K window; plugin explore
inject is ~24K, so a local pin overflows before the first tool. Those types
inherit the parent cloud model. This hook:

- Rewrites an omitted `model` on **native** explore-class types to the host T0
  local id
- Warns (no rewrite) on plugin explore types
- Leaves explicit cloud `model`, reviewers, and `general-purpose` alone

Register (do not also add under `~/.grok/hooks/`):

```json
{
  "matcher": "spawn_subagent|Task",
  "hooks": [
    {
      "type": "command",
      "command": "python3 {AGENT_HOME}/hooks/spawn-subagent-local-pin.py",
      "timeout": 5
    }
  ]
}
```

Restart the session after changing hook registration. Fail-open on errors.

## retarget-grok-plugin-symlinks

`SessionStart` (and `sync-from-claude.sh --verbose`).

`claude plugin update` replaces version dirs (including `unknown`) and deletes
the old Claude cache folder. Grok `~/.grok/plugins/<name>` symlinks go
dangling; plugin hooks then fail with `its plugin folder ... is gone`.

This hook retargets those symlinks from `installed_plugins.json` `installPath`.
Quiet when already correct. Prints healed names on SessionStart. Never
replaces a native (non-symlink) dest. Fail-open.

Register once in host `settings.json` (do not also add under `~/.grok/hooks/`):

```json
{
  "hooks": [
    {
      "type": "command",
      "command": "python3 {AGENT_HOME}/hooks/retarget-grok-plugin-symlinks.py",
      "timeout": 10
    }
  ]
}
```

## sync-from-claude

`SessionStart` (both harnesses; run with `--quiet --no-plugins`).

Keeps `~/.grok` linked to the canonical `~/.claude` tree: `rules`, `commands`,
`scripts`, `memory`, `agents` as directory links, `CLAUDE.md` as a file link,
and each skill as a per-skill link. A skill created natively under
`~/.grok/skills` is moved into `~/.claude/skills` and linked back; dangling
skill links are pruned. The claude.ai `synced` skill bucket is skipped. A
native (non-symlink) destination is never replaced; the script prints a
conflict note instead. Links use a `relink` helper, not `ln -sfn`. Without
`--no-plugins` it also calls `hooks/retarget-grok-plugin-symlinks.py`; that
call is skipped with a note when the hook is not installed. Not shared on
purpose: Grok model pins, `config.toml`, Grok-native hooks, plugin installs.

Register (the script lives next to the other hooks after `install.sh --agent`):

```json
{
  "hooks": [
    {
      "type": "command",
      "command": "bash {AGENT_HOME}/hooks/sync-from-claude.sh --quiet --no-plugins",
      "timeout": 30
    }
  ]
}
```

## inject-global-memory

`SessionStart`

Grok injects the global `{MEMORY_ROOT}/MEMORY.md` index itself; Claude Code
only auto-loads the per-project index. This hook prints the global index as
SessionStart context. It exits silently when `GROK_HOOK_EVENT` is set (Grok
also runs `settings.json` hooks), so Grok does not get the file twice.

Register:

```json
{
  "hooks": [
    {
      "type": "command",
      "command": "bash {AGENT_HOME}/hooks/inject-global-memory.sh",
      "timeout": 10
    }
  ]
}
```

## control-plane-exposure

`PreToolUse` matcher:
`Bash|bash|run_terminal_command|Write|write|Edit|StrReplace`

`UserPromptSubmit` (no matcher) injects the spin-up evidence gate.

**Denies** `kubeadm init` / `join` (not `kubeadm init phase certs`),
k3s/rke2 server installers, `ufw allow` / `iptables ACCEPT` / `0.0.0.0/0`
on API `:6443`, kubelet `:10250`, etcd `:2379`/`:2380`,
controller-manager `:10257`, scheduler `:10259`, Docker `:2375`/`:2376`.
DROP/REJECT of those ports, probes, and `kubectl` stay allowed. Fail-open.
Escape (user must name it): `SYSTEM_SECURITY_ALLOW_WAN_CONTROL_PLANE=1`.

Rule `system-security` + skill `k8s-control-plane-vpn`. Hookify
`.claude/hookify.*.local.md` is a second deny (project CWD). Register
once in host `settings.json` (do not also add under `~/.grok/hooks/`):

```json
{
  "matcher": "Bash|bash|run_terminal_command|Write|write|Edit|StrReplace",
  "hooks": [
    {
      "type": "command",
      "command": "python3 {AGENT_HOME}/hooks/control-plane-exposure.py",
      "timeout": 5
    }
  ]
}
```

Restart the session after changing hook registration.

## prefer-spawn-search

`PreToolUse` matcher:
`grep|Grep|list_dir|LS|Glob|glob|Bash|bash|run_terminal_command`

**Denies** a nested discovery loop: two+ tree-search invocations in one
command, or too many distinct grep/rg/find trees in 10 minutes (env
`SUBAGENTS_FIRST_PARENT_SEARCH_MAX`, default 6 /
`SUBAGENTS_FIRST_PARENT_SEARCH_WINDOW_SEC`). `list_dir` / Glob do not
count. Same tree repeats do not count. A **single** search command stays
allowed, including `$HOME` / `/` / `~/repos`, two directory operands,
cwd `rg`, unscoped `**`, and `rg | head`. Named-file grep, stdin grep
(`ss | grep 11434`), and `git status` stay allowed. `rg 'foo|bar'` is
one search. Fail-open. Escape: `SUBAGENTS_FIRST_ALLOW_PARENT_SEARCH=1`.
Agent-home plus general pack: `harness-rg`.

The deny reason tells the parent: **spawn**. Serial tree-hops after a deny
fill the parent window. Spawn for search → sub-search → sub-sub-search,
dump walks, software install with config+units, or large extract. Several
independent units → skill `agent-graphs`. Bug hunt stays
`find-patch-loop`. One-shot verify stays on the parent. One-off `rg` stays
`rg`. Helper only if the same lookup will recur.

On Grok Build, a nested discovery loop: omit `subagent_type` (cloud
general-purpose). Do not pin plugin explorers to `ollama-gemma4`.

## mempalace-postcompact-index

`PostCompact` (matcher omitted: `manual` and `auto`)

Grok writes full turn text to session `compaction/segment_*.md`. Mining
those files dumps skill-list noise. This hook stages only `INDEX.md`
plus a session pointer, then `mempalace mine DIR --daemon --background`.
The model still files necessary pieces per rule `mempalace-compact-filing`.
Fail-open. Skip when INDEX is unchanged (sha256 marker). Do not also
register under `~/.grok/hooks/` (Claude settings already fire on Grok).

Register:

```json
{
  "hooks": [
    {
      "type": "command",
      "command": "python3 {AGENT_HOME}/hooks/mempalace-postcompact-index.py",
      "timeout": 20
    }
  ]
}
```

Optional env: `MEMPALACE_COMPACT_WING` (default `personal`).
