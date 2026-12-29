# Stale Memory Cleanup

When reading project memory files, identify and clean up files that are stale or recreatable.

## What counts as stale
- **Daily trackers** (e.g., `commitment-tracker-YYYY-MM-DD.md`) older than 3 days
- **Point-in-time snapshots** (e.g., `repo-uncommitted-changes.md`) describing transient state like uncommitted changes, current branch status, or WIP diffs
- **Completed task files** describing work that has been finished, merged, or abandoned
- **JSONL usage logs** (e.g., `~/.firecrawl/model-routing/usage-log.jsonl`) — entries older than 30 days. Prune by reading the file, filtering lines by `ts` field, and rewriting with only recent entries.
- **Temporary research files** for investigations that reached a conclusion — extract the conclusion into a permanent memory, then delete the research file

## What is NOT stale
- Feedback files — permanent user preferences
- Architecture and reference files — durable knowledge
- Person-specific files — accumulate over time, remain relevant
- Runbooks — living operational documents
- Files with unresolved action items or pending decisions

## Cleanup process
1. If the file contains insights worth preserving, extract them into the relevant permanent memory file first
2. Delete the stale file
3. Remove its entry from MEMORY.md
4. Do not ask for confirmation on obviously stale items (daily trackers past 3 days, snapshots of state that has clearly changed). For ambiguous cases, ask.

## Recreatable files
Files whose content can be regenerated from existing sources (git log, API calls, running a command) are lower priority to keep. If they're large and stale, delete them. Examples:
- Git diff snapshots — `git diff` recreates this
- API response caches — re-fetch from the API
- Build output summaries — rebuild to regenerate
