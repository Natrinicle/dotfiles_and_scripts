---
name: signal-backup-v2
description: >
  Use when reading Signal Android backup-v2 archives (SignalBackups,
  unified / secure backups, AEP / account entropy pool, snapshot main
  metadata files, signalbackup-tools v2). Pull a snapshot, decrypt
  one chat with bodies, stream-decrypt attachments, or write HTML.
  Own-device only.
---

# Signal backup v2

Own-device Signal Android **folder** backups (`SignalBackups/`). The
PATH CLI is `signal-backup-v2`. Needs Python 3.11+ and the
`cryptography` package (Debian `python3-cryptography`).

v1 is a single `.backup` SQLCipher file (signalbackup-tools). Signal
APK unpack stays on **reverse-engineering-protocols**.

## Procedure

1. `signal-backup-v2 self-test` — offline; no key, no device.
2. Point ADB: `ANDROID_SERIAL` (or `SIGNAL_BACKUP_SERIAL`). If the
   default server on :5037 is stuck, set `ANDROID_ADB_SERVER_PORT` to
   another port (example `5040`) and start that server. Leave the
   stuck server alone unless the user names `adb kill-server`.
3. `signal-backup-v2 list-remote` — snapshot dirs under
   `SIGNAL_BACKUP_REMOTE` (default `/sdcard/Signal/SignalBackups`).
   The `files/` tree is shared media; do not recurse it.
4. `signal-backup-v2 pull-snapshot signal-backup-YYYY-MM-DD-HH-MM-SS --dest DIR`
   — `metadata`, `main`, and the snapshot `files` **list** only.
5. Write the Account Entropy Pool to a 0600 file. Last non-empty line.
   Display glyphs: `#` → `O`, `=` → `0`, then lowercase alphanumeric.
   Typical path: `$XDG_RUNTIME_DIR/signal-aep` or `${HOME}/.signalkey`.
6. `signal-backup-v2 decrypt --aep-file FILE --snapshot DIR`
   — MAC check, `summary.json`, `messages.jsonl` (counts + ids; no
   body text), `attachments.jsonl` (no `localKey`), `media-names.txt`.
   `--chat-id N` limits chatItems. `--bodies` adds message text (only
   when the user named it). `--write-keys FILE` writes mediaName +
   localKeyHex under `$XDG_RUNTIME_DIR` (never into the export tree).
7. One later blob: `pull-media 64hex --dest-dir DIR` then
   `decrypt-media --aep-file FILE --snapshot DIR --name 64hex --blob PATH --dest OUT`.
8. Whole-thread spare copy (ciphertext never stored):
   `export-thread --aep-file FILE --snapshot DIR --out DIR --chat-id N`
   or, after a decrypt with `--write-keys`:
   `pull-media-decrypt --keys FILE --dest DIR` then
   `export-html --extract DIR --out DIR --chat-id N --media-dir DIR`.
   `pull-media-decrypt` streams `adb exec-out tar` and writes plaintext
   only. Resume skips files whose size already matches.

`main` that starts `SBACKUP\x01` needs `--forward-secrecy-token-file`.
On-device local snapshots have no prefix.

## AEP and output

- Never print the AEP, HKDF output, `localKey`, or message bodies.
- `decrypt --bodies` only when the user names message text in the
  jsonl. Keep that file 0600; do not paste bodies into chat.
- New dirs 0700, files 0600 (`umask 077`). Do not chmod `/tmp`.
- Prefer `pull-media-decrypt` over storing ciphertext plus plaintext.

## Env

| Name | Role |
|------|------|
| `ANDROID_SERIAL` / `SIGNAL_BACKUP_SERIAL` | `adb -s` |
| `ANDROID_ADB_SERVER_PORT` | `adb -P` when :5037 is stuck |
| `SIGNAL_BACKUP_REMOTE` | backup root; default `/sdcard/Signal/SignalBackups` |

## Palace

Entity `Signal backup`. Unique phrase:
`Signal backup v2 AEP HKDF main metadata files 2026-11-30`
(wing `personal` / `tools`). Frame crypto and attachment naming:
`references/protocol.md`. File recovered methods the same turn. Do not
vault the AEP.

## Related

**leftover-account-sessions** (ADB session audit). **mempalace-file-interfaces**
for protocol cards.
