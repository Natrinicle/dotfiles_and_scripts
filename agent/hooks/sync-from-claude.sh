#!/usr/bin/env bash
# Keep Claude Code and Grok agent artifacts in one place.
#
# Canonical home is ~/.claude. Grok links into it:
#   ~/.grok/{rules,commands,scripts,memory,agents} -> ~/.claude/<same>   (dir links)
#   ~/.grok/CLAUDE.md                               -> ~/.claude/CLAUDE.md
#   ~/.grok/skills/<name>                           -> ~/.claude/skills/<name>   (per skill)
#   ~/.grok/plugins/*                               -> Claude plugin cache (retarget script)
#   hooks: ~/.claude/settings.json, read by Grok via [compat.claude] hooks = true
#
# Skills are synced both ways: a native skill dir created under ~/.grok/skills
# (has SKILL.md, no Claude copy) is moved into ~/.claude/skills and linked back.
# Dangling Grok skill links (skill removed from Claude) are pruned.
#
# Not shared on purpose: ~/.grok/AGENTS.md (Grok model pins / routing),
# ~/.grok/config.toml vs ~/.claude/settings.json, ~/.grok/hooks/*.json (Grok-native
# hooks), plugin installs, and the claude.ai cloud skill bucket ~/.claude/skills/synced.
#
# Usage: sync-from-claude.sh [--quiet] [--no-plugins]
# Runs at SessionStart (both harnesses) with --quiet --no-plugins.
# Plugin retarget needs hooks/retarget-grok-plugin-symlinks.py (skipped if absent).
set -euo pipefail

CLAUDE="${HOME}/.claude"
GROK="${HOME}/.grok"
QUIET=0
PLUGINS=1
for a in "$@"; do
	case "$a" in
	--quiet) QUIET=1 ;;
	--no-plugins) PLUGINS=0 ;;
	*)
		echo "unknown arg: $a" >&2
		exit 2
		;;
	esac
done

say() { if ((QUIET == 0)); then echo "$*"; fi; }
note() { echo "sync-from-claude: $*" >&2; } # always shown (changes / problems)

# relink SRC DST: point symlink DST at SRC. Does not rely on `ln -f`
# (some `ln` builds cannot replace a link to a directory).
relink() {
	local src="$1" dst="$2"
	if [[ -L "$dst" && "$(readlink "$dst")" == "$src" ]]; then return 0; fi
	if [[ -L "$dst" ]]; then rm -f "$dst"; fi
	/bin/ln -s "$src" "$dst"
}

# Never link these skill-dir entries into Grok.
SKIP_SKILLS=(synced)
skip_skill() {
	local n
	for n in "${SKIP_SKILLS[@]}"; do [[ "$1" == "$n" ]] && return 0; done
	return 1
}

[[ -d "$GROK" ]] || {
	say "no ~/.grok; nothing to do"
	exit 0
}
mkdir -p "${GROK}/skills" "${GROK}/plugins" "${GROK}/hooks"

# --- Skills: Grok-native -> Claude (adopt) ---------------------------------
for g in "${GROK}/skills"/*; do
	[[ -e "$g" || -L "$g" ]] || continue
	name="$(basename "$g")"
	if [[ -L "$g" ]]; then
		# Prune dangling links (skill deleted on the Claude side).
		if [[ ! -e "$g" ]]; then
			rm -f "$g"
			note "pruned dangling grok skill link: $name"
		fi
		continue
	fi
	[[ -d "$g" && -f "$g/SKILL.md" ]] || continue
	if [[ -e "${CLAUDE}/skills/${name}" ]]; then
		note "CONFLICT: native grok skill '$name' and claude skill both exist; left as-is (merge by hand)"
		continue
	fi
	mv "$g" "${CLAUDE}/skills/${name}"
	relink "${CLAUDE}/skills/${name}" "$g"
	note "adopted grok-native skill into ~/.claude/skills: $name"
done

# --- Skills: Claude -> Grok (link) ------------------------------------------
for skill_dir in "${CLAUDE}/skills"/*/; do
	[[ -d "$skill_dir" ]] || continue
	name="$(basename "$skill_dir")"
	skip_skill "$name" && continue
	target="${GROK}/skills/${name}"
	if [[ -e "$target" && ! -L "$target" ]]; then
		say "skip skill (native): $name"
		continue
	fi
	if [[ ! -L "$target" ]]; then
		note "linked new skill into grok: $name"
	fi
	relink "${skill_dir%/}" "$target"
	say "skill: $name"
done
# Remove links to skipped entries if an older run created them.
for n in "${SKIP_SKILLS[@]}"; do
	if [[ -L "${GROK}/skills/${n}" ]]; then rm -f "${GROK}/skills/${n}"; fi
done

# --- Directory links ----------------------------------------------------------
for name in commands rules scripts memory agents; do
	src="${CLAUDE}/${name}"
	dst="${GROK}/${name}"
	[[ -e "$src" ]] || continue
	if [[ -e "$dst" && ! -L "$dst" ]]; then
		note "skip ${name}: native dir exists at ${dst} (merge by hand)"
		continue
	fi
	relink "$src" "$dst"
	say "link: ${name}"
done

# --- CLAUDE.md ----------------------------------------------------------------
if [[ -f "${CLAUDE}/CLAUDE.md" ]]; then
	if [[ -e "${GROK}/CLAUDE.md" && ! -L "${GROK}/CLAUDE.md" ]]; then
		note "skip CLAUDE.md: native file at ${GROK}/CLAUDE.md"
	else
		relink "${CLAUDE}/CLAUDE.md" "${GROK}/CLAUDE.md"
		say "link: CLAUDE.md"
	fi
fi

# --- Plugins (also its own SessionStart hook) -------------------------------
if ((PLUGINS == 1)); then
	if [[ -f "${CLAUDE}/hooks/retarget-grok-plugin-symlinks.py" ]]; then
		python3 "${CLAUDE}/hooks/retarget-grok-plugin-symlinks.py" --verbose
	else
		note "skip plugins: ${CLAUDE}/hooks/retarget-grok-plugin-symlinks.py not installed"
	fi
fi

say "Done. Start a new Grok session for full reload. Verify with: grok inspect"
