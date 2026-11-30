# Signal Android backup v2

as_of: 2026-11-30
status: current
kind: protocol

## Layout

```text
SignalBackups/
  files/<first2hex>/<64hex>          # shared attachment blobs
  signal-backup-YYYY-MM-DD-HH-MM-SS/
    metadata                         # ~36 bytes, version + EncryptedBackupId
    main                             # gzip BackupInfo + Frame protos
    files                            # length-delimited name list, not blobs
```

v1 is a single `.backup` of SQLCipher frames. This card is the folder
format (unified / secure / local snapshots).

## Key

64-character Account Entropy Pool (AEP). On-screen `#` is stored `O`,
`=` is stored `0`. Normalize to lowercase ASCII alphanumeric.

HKDF-SHA256 (salt all-zero when omitted):

| Info | IKM | Out |
|------|-----|-----|
| `20240801_SIGNAL_BACKUP_KEY` | AEP ASCII | BackupKey 32 |
| `20241011_SIGNAL_LOCAL_BACKUP_METADATA_KEY` | BackupKey | AES-256-CTR key 32 |
| `20241007_SIGNAL_BACKUP_ENCRYPT_MESSAGE_BACKUP:` + backupId | BackupKey | HMAC 32 \|\| AES 32 |
| `20250708_SIGNAL_BACKUP_ENCRYPT_MESSAGE_BACKUP:` + backupId | BackupKey, salt = forward-secrecy token | HMAC 32 \|\| AES 32 |

Local metadata field 2 `EncryptedBackupId`: 12-byte IV, AES-256-CTR
(IV padded to 16 with a 32-bit zero counter). Plaintext is 16-byte
`backupId`. No ACI required for local snapshots.

`20241024_SIGNAL_BACKUP_ID:` + ACI is the cloud backup-id path.

## `main`

Optional prefix `SBACKUP\x01` + varint + token blob (forward secrecy).
On-device local snapshots omit it.

Then `IV (16) || AES-256-CBC PKCS7 || HMAC-SHA256 (32)`. MAC covers
IV+ciphertext. Inner payload is gzip. Stream is varint BackupInfo then
varint Frame messages (`signal.backup`).

Frame tags: 1 account, 2 recipient, 3 chat, 4 chatItem, then sticker /
call / folder frames. Recipient dest: 2 contact, 3 group, 5 self.
ChatItem kind: 11 standard, 12 contact, 13 sticker, 14 remote-delete,
15 update, 18 view-once. Direction: 8 incoming, 9 outgoing, 10
directionless.

Order: one AccountData first; IDs before referencers; ChatItems in
global render order. Standard body is
`chatItem.standardMessage.text.body` (field 11 → 2 → 1). Do not walk
arbitrary nested field 13 as body text.

## Attachments

Independent `IV || AES-256-CBC || HMAC-SHA256` under a 64-byte
`localKey` (AES 32 \|\| MAC 32). `mediaName` =
hex(SHA-256(plaintextHash \|\| localKey)). Path
`files/<first2hex>/<64hex>`. Locator sits on FilePointer field 13
(localKey field 9, plaintextHash field 10, size field 3). Pointer
contentType field 4, fileName field 7.

Walk ChatItem attachments from MessageAttachment field 1, quote
thumbnails via Quote.attachment.thumbnail.filePointer, sticker field
5, view-once, contact avatar. Padded ciphertext length follows ~1.05^n
with a 541-byte floor; trim to locator size after unpad.

## Tools

- PATH `signal-backup-v2` (this skill).
- libsignal `rust/message-backup` — official validator.
- bepaald/signalbackup-tools — v1 SQLCipher. WIP #382. Branch
  `signalbackup-tools_bv2` (BACKUPV2) decrypts v2 into SQL.
- NaomiAmethyst/signalbackup (`sigbackup` `crypto.py`) — working v2
  crypto reference.

## Source

Live local snapshot + libsignal BackupKey HKDF infos, 2026-11-30.
Unique phrase: `Signal backup v2 AEP HKDF main metadata files 2026-11-30`.
