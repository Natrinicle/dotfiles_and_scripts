---
paths:
  - "**"
---

# Prefer Helper Scripts

When a host procedure is a **repeatable sequence** (pinentry, dialogs, session
dbus, PATH bootstrapping, retries around a local binary), **do not re-derive
it in the parent thought loop**. Look for a helper **before** inlining or
spawning a child to run the same steps.

A helper pays off when the **same lookup will recur** (same API, same tree,
same diagnostic bundle). A one-off search stays `rg` / `grep`. Authoring a
script for a one-time hunt costs more tokens than the greps.

**Do this first:**

1. Look on `PATH`, `{AGENT_HOME}/scripts/`, and the general pack `bin/` for a
   helper.
2. If it exists, **call it**. Do not inline the same kdialog / pinentry /
   KWin / loopback steps as a one-off compound command.
3. Write a new helper this turn only when that lookup will be repeated.
   Copy it into the general pack `bin/` plus `{AGENT_HOME}/scripts/` (and
   `~/.local/bin`), then call it. Two greps in this turn are still one-off
   unless the same bundle will be searched again.
4. Reusable multi-grep diagnostics (router iptables, current clients,
   system statistics) is that shape. A one-shot verify (`ss -tnp | grep
   11434` to check a port opened) stays on the parent — spawn tax exceeds
   the output, and a helper for a one-time check is waste.
5. If it is missing and you are about to reconstruct **3+** of those
   host-procedure steps (pinentry, dialogs, session dbus), **write the
   helper this turn** (same copy path), then call it.

Do not spawn a subagent only to run a short command sequence a helper should
own. A single command (`rg`, `systemctl status`, `git status`) and a single
command piped into grep stay on the parent (rule `subagents-first`). The
hook allows `ss | grep foo | grep bar`; still prefer a helper when that
pipeline is a reusable diagnostic.

## Git GPG commits

Signed `git commit`: `gpg-git-commit -C REPO --title STR -- git-commit-args`.
Never `--no-gpg-sign`. Never paste a passphrase into the transcript.

## Agent-home search

Search `{AGENT_HOME}` (`~/.claude`), `~/.grok`, and the general pack in
**one** `rg`: `harness-rg PATTERN`. Do not fire a native `grep` per copy.
`--self-test` is offline.

## Zulip retrieval

Read Zulip JSON (`/json/users/me`, `/json/messages`): `zulip-fetch`.
Do not copy Electron Chromium Cookies sqlite, guess CSRF cookie names, or
inline `/json/messages` curls in the parent. GET only. Never print cookies
or API keys. Site from `ZULIP_SITE`, `~/.config/zulip-fetch/site`, or
`~/.zuliprc`. Session cookies from the Flatpak Electron app
(`org.zulip.Zulip` default) `Partitions/webviewsession/Cookies` (copy; the
live sqlite is locked). Fallback: `~/.zuliprc` HTTP Basic against
`/api/v1/*`. `--self-test` is offline. Posting a message is not this helper.

## Do not

- Write a helper for a one-off search. Call `rg` instead.
- Spend thought cycles rediscovering session `DISPLAY` / `WAYLAND_DISPLAY` /
  `DBUS_SESSION_BUS_ADDRESS` for pinentry.
- Inline `kdialog --password` plus a throwaway `/tmp` gpg wrapper.
- Skip signing because pinentry timed out.
- Re-derive Zulip Electron cookie copy, `__Host-csrftoken`, or narrow JSON.

Landing still follows **ask-before-remote-actions**. Pack copy follows
**skill-toolkit-sync**.
