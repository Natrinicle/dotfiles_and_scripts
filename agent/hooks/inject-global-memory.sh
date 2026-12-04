#!/usr/bin/env bash
# SessionStart: give Claude Code the same global memory index Grok gets.
#
# Grok injects ~/.claude/memory/MEMORY.md itself ([memory.initial_injection] in
# ~/.grok/config.toml; ~/.grok/memory -> ~/.claude/memory). Claude Code only
# auto-loads the per-project memory index, so this hook prints the global index
# as SessionStart context. Grok also runs ~/.claude/settings.json hooks
# ([compat.claude] hooks = true) and sets GROK_HOOK_EVENT; skip there so Grok
# does not get the file twice.
set -euo pipefail

if [[ -n "${GROK_HOOK_EVENT:-}" ]]; then
	exit 0
fi

MEM="${HOME}/.claude/memory/MEMORY.md"
[[ -f "$MEM" ]] || exit 0

printf '=== Global memory index (~/.claude/memory/MEMORY.md, shared with Grok) ===\n'
printf 'Durable facts live in MemPalace first (rule prefer-mempalace); this index points at harness files.\n\n'
cat "$MEM"
