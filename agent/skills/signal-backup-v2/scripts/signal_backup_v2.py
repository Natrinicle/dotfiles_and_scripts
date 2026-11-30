#!/usr/bin/env python3
"""Signal Android backup-v2 local snapshots: decrypt, index, pull one blob.

Never prints the account entropy pool, derived keys, localKey, or message
bodies (unless decrypt --bodies). Own-device archives only.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import shlex
import struct
import subprocess
import sys
import tempfile
import zlib
from collections import Counter
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import BinaryIO

from cryptography.hazmat.primitives import padding as _padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

INFO_BACKUP_KEY = b"20240801_SIGNAL_BACKUP_KEY"
INFO_LOCAL_METADATA_KEY = b"20241011_SIGNAL_LOCAL_BACKUP_METADATA_KEY"
INFO_MESSAGE_BACKUP = b"20241007_SIGNAL_BACKUP_ENCRYPT_MESSAGE_BACKUP:"
INFO_MESSAGE_BACKUP_FS = b"20250708_SIGNAL_BACKUP_ENCRYPT_MESSAGE_BACKUP:"
MAGIC = b"SBACKUP\x01"
MAC_SIZE = 32
IV_SIZE = 16
AEP_LENGTH = 64
MAX_FRAME_LENGTH = 25 * 1024 * 1024
CHUNK = 1 << 20
DISPLAY_TO_STORAGE = {"#": "O", "=": "0"}
DEFAULT_REMOTE = "/sdcard/Signal/SignalBackups"

FRAME_NAMES = {
    1: "account",
    2: "recipient",
    3: "chat",
    4: "chatItem",
    5: "installedStickerPack",
    6: "adHocCall",
    7: "notificationProfile",
    8: "chatFolder",
    9: "hiddenStickerPack",
    10: "favoriteStickerList",
}
RECIPIENT_DEST = {
    2: "contact",
    3: "group",
    4: "distributionList",
    5: "self",
    6: "releaseNotes",
    7: "callLink",
    8: "deletedContact",
}
CHATITEM_KIND = {
    11: "standardMessage",
    12: "contactMessage",
    13: "stickerMessage",
    14: "remoteDeletedMessage",
    15: "updateMessage",
    16: "paymentNotification",
    17: "giftBadge",
    18: "viewOnceMessage",
    19: "directStoryReplyMessage",
    20: "poll",
    22: "adminDeletedMessage",
}
DIRECTION = {8: "incoming", 9: "outgoing", 10: "directionless"}


class AccountEntropyPoolError(ValueError):
    """Backup key is not a 64-character account entropy pool."""


class MacMismatch(Exception):
    """Wrong key, or the file is corrupt/truncated."""


def hkdf_sha256(ikm: bytes, salt: bytes | None, info: bytes, length: int) -> bytes:
    prk = hmac.new(salt if salt else b"\x00" * 32, ikm, hashlib.sha256).digest()
    out, block, counter = b"", b"", 1
    while len(out) < length:
        block = hmac.new(prk, block + info + bytes([counter]), hashlib.sha256).digest()
        out += block
        counter += 1
    return out[:length]


def normalize_aep(value: str) -> str:
    converted = "".join(DISPLAY_TO_STORAGE.get(c, c) for c in value.strip())
    stripped = "".join(c for c in converted if c.isascii() and c.isalnum()).lower()
    if len(stripped) != AEP_LENGTH:
        raise AccountEntropyPoolError(
            f"backup key must be {AEP_LENGTH} alphanumeric characters, got {len(stripped)}"
        )
    return stripped


def load_aep(path: Path) -> str:
    lines = [
        ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()
    ]
    if not lines:
        raise AccountEntropyPoolError(f"empty AEP file {path}")
    return normalize_aep(lines[-1])


def _varint(buf: bytes, pos: int, end: int) -> tuple[int, int]:
    result = shift = 0
    while pos < end:
        b = buf[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if not b & 0x80:
            return result, pos
        shift += 7
        if shift > 70:
            raise ValueError("varint too long")
    raise ValueError("truncated varint")


def proto_fields(buf: bytes, offset: int = 0, end: int | None = None):
    if end is None:
        end = len(buf)
    pos = offset
    while pos < end:
        key, pos = _varint(buf, pos, end)
        field = key >> 3
        wtype = key & 7
        start = pos
        if wtype == 0:
            _, pos = _varint(buf, pos, end)
            yield field, wtype, buf[start:pos]
        elif wtype == 1:
            pos += 8
            if pos > end:
                raise ValueError("truncated i64")
            yield field, wtype, buf[start:pos]
        elif wtype == 2:
            length, pos = _varint(buf, pos, end)
            start = pos
            pos += length
            if pos > end:
                raise ValueError("truncated len-delim")
            yield field, wtype, buf[start:pos]
        elif wtype == 5:
            pos += 4
            if pos > end:
                raise ValueError("truncated i32")
            yield field, wtype, buf[start:pos]
        else:
            raise ValueError(f"unsupported wire type {wtype}")


def field_map(buf: bytes) -> dict[int, list[bytes]]:
    out: dict[int, list[bytes]] = {}
    for field, _w, data in proto_fields(buf):
        out.setdefault(field, []).append(data)
    return out


def first(m: dict[int, list[bytes]], n: int) -> bytes | None:
    vals = m.get(n)
    return vals[0] if vals else None


def u64(raw: bytes) -> int:
    n, _ = _varint(raw, 0, len(raw))
    return n


def aes256_ctr32(key: bytes, nonce: bytes, data: bytes) -> bytes:
    if len(nonce) != 12:
        raise ValueError("nonce must be 12 bytes")
    iv = nonce + struct.pack(">I", 0)
    cipher = Cipher(algorithms.AES(key), modes.CTR(iv)).encryptor()
    return cipher.update(data) + cipher.finalize()


def decrypt_backup_id(metadata: bytes, metadata_key: bytes) -> bytes:
    enc = first(field_map(metadata), 2)
    if enc is None:
        raise SystemExit("metadata missing EncryptedBackupId")
    enc_m = field_map(enc)
    iv = first(enc_m, 1)
    ct = first(enc_m, 2)
    if iv is None or ct is None or len(iv) != 12:
        raise SystemExit("bad EncryptedBackupId")
    return aes256_ctr32(metadata_key, iv, ct)


def prefix_length(path: Path) -> int:
    with path.open("rb") as handle:
        head = handle.read(len(MAGIC))
        if head != MAGIC:
            return 0
        length, consumed = _read_varint_file(handle)
        if length is None or length < 0 or length > 16 * 1024:
            raise SystemExit(f"invalid forward-secrecy length {length}")
        return len(MAGIC) + consumed + length


def _read_varint_file(handle: BinaryIO) -> tuple[int | None, int]:
    result = shift = consumed = 0
    while shift <= 35:
        byte = handle.read(1)
        if not byte:
            return None, consumed
        consumed += 1
        value = byte[0]
        result |= (value & 0x7F) << shift
        if not value & 0x80:
            return result, consumed
        shift += 7
    raise SystemExit("malformed prefix varint")


def verify_backup_mac(path: Path, mac_key: bytes, offset: int) -> None:
    total = path.stat().st_size
    body = total - offset
    if body < IV_SIZE + MAC_SIZE:
        raise MacMismatch("main too short")
    digest = hmac.new(mac_key, digestmod=hashlib.sha256)
    remaining = body - MAC_SIZE
    with path.open("rb") as handle:
        handle.seek(offset)
        while remaining:
            chunk = handle.read(min(CHUNK, remaining))
            if not chunk:
                raise MacMismatch("main ended early during MAC")
            digest.update(chunk)
            remaining -= len(chunk)
        expected = handle.read(MAC_SIZE)
    if not hmac.compare_digest(digest.digest(), expected):
        raise MacMismatch("MAC_FAIL")


def decrypted_chunks(path: Path, aes_key: bytes, offset: int) -> Iterator[bytes]:
    total = path.stat().st_size
    with path.open("rb") as handle:
        handle.seek(offset)
        iv = handle.read(IV_SIZE)
        if len(iv) != IV_SIZE:
            raise SystemExit("main truncated at IV")
        decryptor = Cipher(algorithms.AES(aes_key), modes.CBC(iv)).decryptor()
        unpadder = _padding.PKCS7(128).unpadder()
        remaining = total - offset - IV_SIZE - MAC_SIZE
        while remaining > 0:
            chunk = handle.read(min(CHUNK, remaining))
            if not chunk:
                raise SystemExit("main truncated in ciphertext")
            remaining -= len(chunk)
            yield unpadder.update(decryptor.update(chunk))
        yield unpadder.update(decryptor.finalize()) + unpadder.finalize()


def gunzip(chunks: Iterable[bytes]) -> Iterator[bytes]:
    decompressor = zlib.decompressobj(16 + zlib.MAX_WBITS)
    for chunk in chunks:
        if chunk:
            out = decompressor.decompress(chunk)
            if out:
                yield out
    tail = decompressor.flush()
    if tail:
        yield tail


def _peek_varint(buffer: bytearray) -> tuple[int | None, int]:
    result = shift = 0
    for index, value in enumerate(buffer[:5]):
        result |= (value & 0x7F) << shift
        if not value & 0x80:
            return result, index + 1
        shift += 7
    return None, 0


def iter_length_delimited(chunks: Iterable[bytes]) -> Iterator[bytes]:
    buffer = bytearray()
    source = iter(chunks)
    exhausted = False

    def fill() -> bool:
        nonlocal exhausted
        if exhausted:
            return False
        try:
            buffer.extend(next(source))
        except StopIteration:
            exhausted = True
            return False
        return True

    while True:
        length = header = None
        while True:
            length, header = _peek_varint(buffer)
            if length is not None or not fill():
                break
        if length is None:
            return
        if length > MAX_FRAME_LENGTH:
            raise SystemExit(f"frame length {length} exceeds limit")
        while len(buffer) < header + length:
            if not fill():
                raise SystemExit("truncated frame")
        yield bytes(buffer[header : header + length])
        del buffer[: header + length]


def parse_snapshot_files_list(path: Path) -> list[str]:
    data = path.read_bytes()
    names: list[str] = []
    pos = 0
    end = len(data)
    while pos < end:
        length, pos = _varint(data, pos, end)
        rec = data[pos : pos + length]
        pos += length
        name = (first(field_map(rec), 1) or b"").decode("ascii", "replace")
        if name:
            names.append(name)
    return names


def standard_body(chat_item: bytes) -> str:
    item = first(field_map(chat_item), 11)
    if item is None:
        return ""
    text = first(field_map(item), 2)
    if text is None:
        return ""
    body = first(field_map(text), 1)
    if body is None:
        return ""
    return body.decode("utf-8", "replace")


def locator_record(pointer: bytes) -> dict[str, object] | None:
    pm = field_map(pointer)
    loc = first(pm, 13)
    if loc is None:
        return None
    lm = field_map(loc)
    local_key = first(lm, 9)
    plaintext_hash = first(lm, 10)
    if not local_key or not plaintext_hash:
        return None
    size_raw = first(lm, 3)
    content_type = (first(pm, 4) or b"").decode("utf-8", "replace")
    file_name = (first(pm, 7) or b"").decode("utf-8", "replace")
    media_name = hashlib.sha256(plaintext_hash + local_key).hexdigest()
    return {
        "mediaName": media_name,
        "remoteRel": f"files/{media_name[:2]}/{media_name}",
        "size": u64(size_raw) if size_raw else 0,
        "contentType": content_type,
        "fileName": file_name,
        "localKey": local_key,
    }


def _add_pointer(ptr: bytes | None, acc: list[bytes]) -> None:
    if ptr:
        acc.append(ptr)


def collect_chatitem_pointers(chat_item: bytes) -> list[bytes]:
    acc: list[bytes] = []
    cm = field_map(chat_item)
    std = first(cm, 11)
    if std is not None:
        sm = field_map(std)
        quote = first(sm, 1)
        if quote is not None:
            for att in field_map(quote).get(4, []):
                thumb = first(field_map(att), 3)
                if thumb is not None:
                    _add_pointer(first(field_map(thumb), 1), acc)
        for att in sm.get(3, []):
            _add_pointer(first(field_map(att), 1), acc)
        for prev in sm.get(4, []):
            _add_pointer(first(field_map(prev), 3), acc)
        _add_pointer(first(sm, 5), acc)
    sticker_msg = first(cm, 13)
    if sticker_msg is not None:
        sticker = first(field_map(sticker_msg), 1)
        if sticker is not None:
            _add_pointer(first(field_map(sticker), 5), acc)
    view_once = first(cm, 18)
    if view_once is not None:
        att = first(field_map(view_once), 1)
        if att is not None:
            _add_pointer(first(field_map(att), 1), acc)
    contact_msg = first(cm, 12)
    if contact_msg is not None:
        contact = first(field_map(contact_msg), 1)
        if contact is not None:
            _add_pointer(first(field_map(contact), 6), acc)
    return acc


def snapshot_keys(
    aep: str, metadata: bytes, fs_token: bytes | None = None
) -> tuple[bytes, bytes, int]:
    backup_key = hkdf_sha256(aep.encode("ascii"), None, INFO_BACKUP_KEY, 32)
    metadata_key = hkdf_sha256(backup_key, None, INFO_LOCAL_METADATA_KEY, 32)
    backup_id = decrypt_backup_id(metadata, metadata_key)
    if fs_token is None:
        material = hkdf_sha256(backup_key, None, INFO_MESSAGE_BACKUP + backup_id, 64)
    else:
        material = hkdf_sha256(
            backup_key, fs_token, INFO_MESSAGE_BACKUP_FS + backup_id, 64
        )
    return material[:32], material[32:], u64(first(field_map(metadata), 1) or b"\x00")


def iter_frames(main_path: Path, aes_key: bytes, offset: int) -> Iterator[bytes]:
    return iter_length_delimited(gunzip(decrypted_chunks(main_path, aes_key, offset)))


def decrypt_attachment_blob(
    path: Path, local_key: bytes, plaintext_size: int | None = None
) -> bytes:
    if len(local_key) != 64:
        raise ValueError("local key must be 64 bytes")
    aes_key, mac_key = local_key[:32], local_key[32:]
    total = path.stat().st_size
    if total < IV_SIZE + MAC_SIZE:
        raise MacMismatch(f"{path} is too short")
    with path.open("rb") as handle:
        digest = hmac.new(mac_key, digestmod=hashlib.sha256)
        remaining = total - MAC_SIZE
        while remaining:
            chunk = handle.read(min(CHUNK, remaining))
            if not chunk:
                raise MacMismatch(f"{path} ended early")
            digest.update(chunk)
            remaining -= len(chunk)
        if not hmac.compare_digest(digest.digest(), handle.read(MAC_SIZE)):
            raise MacMismatch("attachment MAC_FAIL")
        handle.seek(0)
        iv = handle.read(IV_SIZE)
        decryptor = Cipher(algorithms.AES(aes_key), modes.CBC(iv)).decryptor()
        unpadder = _padding.PKCS7(128).unpadder()
        remaining = total - IV_SIZE - MAC_SIZE
        out = bytearray()
        while remaining > 0:
            chunk = handle.read(min(CHUNK, remaining))
            if not chunk:
                raise ValueError(f"{path} truncated")
            remaining -= len(chunk)
            out.extend(unpadder.update(decryptor.update(chunk)))
        out.extend(unpadder.update(decryptor.finalize()) + unpadder.finalize())
    if plaintext_size is not None:
        return bytes(out[:plaintext_size])
    return bytes(out)


def chmod_private_dir(path: Path) -> None:
    """Create path. chmod 0700 only when this call created the leaf."""
    existed = path.exists()
    path.mkdir(parents=True, exist_ok=True)
    if not existed:
        path.chmod(0o700)


def chmod_private_file(path: Path) -> None:
    path.chmod(0o600)


def adb_cmd() -> list[str]:
    cmd = ["adb"]
    port = os.environ.get("ANDROID_ADB_SERVER_PORT")
    if port:
        cmd += ["-P", port]
    serial = os.environ.get("ANDROID_SERIAL") or os.environ.get("SIGNAL_BACKUP_SERIAL")
    if serial:
        cmd += ["-s", serial]
    return cmd


def remote_root() -> str:
    return os.environ.get("SIGNAL_BACKUP_REMOTE", DEFAULT_REMOTE).rstrip("/")


def run_adb(
    args: list[str], *, capture: bool = True
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*adb_cmd(), *args],
        check=False,
        capture_output=capture,
        text=True,
    )


def cmd_self_test() -> int:
    aep = normalize_aep(
        "AAAA####====bbbbCCCC0000ddddEEEE1111ffffGGGG2222hhhhIIIIjjjjkkkk"
    )
    assert len(aep) == 64
    assert "#" not in aep and "=" not in aep
    key = hkdf_sha256(aep.encode("ascii"), None, INFO_BACKUP_KEY, 32)
    assert len(key) == 32
    rec = b"\x0a\x40" + b"a" * 64
    blob = bytes([len(rec)]) + rec
    fd, tmp_name = tempfile.mkstemp(prefix="sbv2-")
    os.close(fd)
    tmp = Path(tmp_name)
    fd2, blob_name = tempfile.mkstemp(prefix="sbv2-att-")
    os.close(fd2)
    blob_path = Path(blob_name)
    try:
        tmp.write_bytes(blob)
        names = parse_snapshot_files_list(tmp)
        assert names == ["a" * 64]
        local_key = os.urandom(64)
        aes_key, mac_key = local_key[:32], local_key[32:]
        iv = os.urandom(16)
        padder = _padding.PKCS7(128).padder()
        plaintext = b"hello-signal-backup-v2"
        padded = padder.update(plaintext) + padder.finalize()
        encryptor = Cipher(algorithms.AES(aes_key), modes.CBC(iv)).encryptor()
        ciphertext = encryptor.update(padded) + encryptor.finalize()
        body = iv + ciphertext
        blob_path.write_bytes(body + hmac.new(mac_key, body, hashlib.sha256).digest())
        assert (
            decrypt_attachment_blob(blob_path, local_key, len(plaintext)) == plaintext
        )
    finally:
        tmp.unlink(missing_ok=True)
        blob_path.unlink(missing_ok=True)
    print(json.dumps({"self_test": "ok"}))
    return 0


def cmd_list_remote() -> int:
    root = remote_root()
    proc = run_adb(["shell", f"ls -la -- {shlex.quote(root)}"])
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or proc.stdout or "adb ls failed\n")
        return proc.returncode or 1
    print(proc.stdout, end="")
    return 0


def cmd_pull_snapshot(name: str, dest: Path) -> int:
    root = remote_root()
    snap_remote = f"{root}/{name}"
    chmod_private_dir(dest)
    for part in ("metadata", "main", "files"):
        local = dest / part
        proc = run_adb(["pull", f"{snap_remote}/{part}", str(local)], capture=True)
        if proc.returncode != 0:
            sys.stderr.write(proc.stderr or proc.stdout or f"pull {part} failed\n")
            return proc.returncode or 1
        chmod_private_file(local)
        print(json.dumps({"pulled": part, "bytes": local.stat().st_size}))
    return 0


def cmd_pull_media(media_name: str, dest_dir: Path) -> int:
    if len(media_name) != 64 or any(c not in "0123456789abcdef" for c in media_name):
        raise SystemExit("mediaName must be 64 lowercase hex chars")
    chmod_private_dir(dest_dir)
    remote = f"{remote_root()}/files/{media_name[:2]}/{media_name}"
    local = dest_dir / media_name
    proc = run_adb(["pull", remote, str(local)], capture=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or proc.stdout or "pull media failed\n")
        return proc.returncode or 1
    chmod_private_file(local)
    print(json.dumps({"pulled": str(local), "bytes": local.stat().st_size}))
    return 0


def cmd_decrypt(
    aep_path: Path,
    snapshot: Path,
    out_dir: Path | None,
    *,
    bodies: bool,
    fs_token_path: Path | None,
) -> int:
    aep = load_aep(aep_path)
    out = out_dir or (snapshot / "extract")
    chmod_private_dir(out)
    metadata = (snapshot / "metadata").read_bytes()
    fs_token = fs_token_path.read_bytes() if fs_token_path else None
    main_path = snapshot / "main"
    offset = prefix_length(main_path)
    if offset and fs_token is None:
        raise SystemExit(
            "main has SBACKUP forward-secrecy prefix; pass --forward-secrecy-token-file"
        )
    try:
        hmac_key, aes_key, meta_version = snapshot_keys(aep, metadata, fs_token)
        verify_backup_mac(main_path, hmac_key, offset)
    except MacMismatch as exc:
        raise SystemExit(str(exc)) from exc

    frames = iter_frames(main_path, aes_key, offset)
    info_raw = next(frames)
    info = field_map(info_raw)
    backup_version = u64(first(info, 1) or b"\x00")
    backup_time_ms = u64(first(info, 2) or b"\x00")
    current_app = (first(info, 4) or b"").decode("utf-8", "replace")
    first_app = (first(info, 5) or b"").decode("utf-8", "replace")

    frame_counts: Counter[str] = Counter()
    recipient_counts: Counter[str] = Counter()
    chatitem_counts: Counter[str] = Counter()
    direction_counts: Counter[str] = Counter()
    chats = 0
    body_chars = 0
    standard_with_body = 0
    attachment_count = 0
    content_types: Counter[str] = Counter()

    messages_path = out / "messages.jsonl"
    attachments_path = out / "attachments.jsonl"
    files_list_path = snapshot / "files"
    listed_names: list[str] = []
    if files_list_path.is_file():
        listed_names = parse_snapshot_files_list(files_list_path)
        names_path = out / "media-names.txt"
        names_path.write_text("\n".join(listed_names) + "\n", encoding="ascii")
        chmod_private_file(names_path)
    listed_set = set(listed_names)

    with (
        messages_path.open("w", encoding="utf-8") as fh,
        attachments_path.open("w", encoding="utf-8") as afh,
    ):
        for raw in frames:
            fmap = field_map(raw)
            item_fields = [f for f in fmap if f in FRAME_NAMES]
            if not item_fields:
                frame_counts["empty_or_unknown"] += 1
                continue
            name = FRAME_NAMES[item_fields[0]]
            frame_counts[name] += 1
            payload = first(fmap, item_fields[0]) or b""
            if name == "recipient":
                rm = field_map(payload)
                dest = [f for f in rm if f in RECIPIENT_DEST]
                recipient_counts[RECIPIENT_DEST[dest[0]] if dest else "unset"] += 1
            elif name == "chat":
                chats += 1
            elif name == "chatItem":
                cm = field_map(payload)
                kinds = [f for f in cm if f in CHATITEM_KIND]
                kind = CHATITEM_KIND[kinds[0]] if kinds else "unset"
                dirs = [f for f in cm if f in DIRECTION]
                direction = DIRECTION[dirs[0]] if dirs else "unset"
                chatitem_counts[kind] += 1
                direction_counts[direction] += 1
                body = standard_body(payload) if kind == "standardMessage" else ""
                body_chars += len(body)
                if body:
                    standard_with_body += 1
                row = {
                    "chatId": u64(first(cm, 1) or b"\x00"),
                    "authorId": u64(first(cm, 2) or b"\x00"),
                    "dateSent": u64(first(cm, 3) or b"\x00"),
                    "direction": direction,
                    "kind": kind,
                    "bodyChars": len(body),
                }
                if bodies:
                    row["body"] = body
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                chat_id = row["chatId"]
                date_sent = row["dateSent"]
                seen: set[str] = set()
                for ptr in collect_chatitem_pointers(payload):
                    rec = locator_record(ptr)
                    if rec is None:
                        continue
                    key = rec["mediaName"]
                    if key in seen:
                        continue
                    seen.add(key)
                    rec.pop("localKey", None)
                    rec["chatId"] = chat_id
                    rec["dateSent"] = date_sent
                    rec["inSnapshotFilesList"] = key in listed_set
                    afh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    attachment_count += 1
                    content_types[rec["contentType"] or "unset"] += 1

    chmod_private_file(messages_path)
    chmod_private_file(attachments_path)
    when = (
        datetime.fromtimestamp(backup_time_ms / 1000, tz=UTC).isoformat()
        if backup_time_ms
        else None
    )
    summary = {
        "mac": "ok",
        "metadataVersion": meta_version,
        "backupInfoVersion": backup_version,
        "backupTimeUtc": when,
        "currentAppVersion": current_app,
        "firstAppVersion": first_app,
        "forwardSecrecyPrefixBytes": offset,
        "frames": dict(frame_counts),
        "recipients": dict(recipient_counts),
        "chats": chats,
        "chatItems": dict(chatitem_counts),
        "direction": dict(direction_counts),
        "standardMessagesWithBody": standard_with_body,
        "standardBodyChars": body_chars,
        "snapshotFilesListCount": len(listed_names),
        "attachmentsIndexed": attachment_count,
        "attachmentContentTypes": dict(content_types),
        "messagesJsonl": str(messages_path),
        "attachmentsJsonl": str(attachments_path),
        "bodiesWritten": bodies,
    }
    summary_path = out / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    chmod_private_file(summary_path)
    print(json.dumps(summary, indent=2))
    return 0


def find_attachment(
    aep: str,
    snapshot: Path,
    media_name: str,
    fs_token: bytes | None,
) -> dict[str, object] | None:
    metadata = (snapshot / "metadata").read_bytes()
    main_path = snapshot / "main"
    offset = prefix_length(main_path)
    if offset and fs_token is None:
        raise SystemExit(
            "main has SBACKUP forward-secrecy prefix; pass --forward-secrecy-token-file"
        )
    hmac_key, aes_key, _meta = snapshot_keys(aep, metadata, fs_token)
    verify_backup_mac(main_path, hmac_key, offset)
    frames = iter_frames(main_path, aes_key, offset)
    next(frames)  # BackupInfo
    for raw in frames:
        fmap = field_map(raw)
        payload = first(fmap, 4)
        if payload is None:
            continue
        for ptr in collect_chatitem_pointers(payload):
            rec = locator_record(ptr)
            if rec and rec["mediaName"] == media_name:
                return rec
    return None


def cmd_decrypt_media(
    aep_path: Path,
    snapshot: Path,
    media_name: str,
    blob: Path,
    dest: Path,
    fs_token_path: Path | None,
) -> int:
    aep = load_aep(aep_path)
    fs_token = fs_token_path.read_bytes() if fs_token_path else None
    try:
        rec = find_attachment(aep, snapshot, media_name, fs_token)
    except MacMismatch as exc:
        raise SystemExit(str(exc)) from exc
    if rec is None:
        raise SystemExit("mediaName not found in snapshot chat items")
    local_key = rec["localKey"]
    try:
        plaintext = decrypt_attachment_blob(blob, local_key, rec["size"] or None)
    except MacMismatch as exc:
        raise SystemExit(str(exc)) from exc
    chmod_private_dir(dest.parent)
    dest.write_bytes(plaintext)
    chmod_private_file(dest)
    print(
        json.dumps(
            {
                "wrote": str(dest),
                "bytes": len(plaintext),
                "contentType": rec["contentType"],
            }
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="signal-backup-v2")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("self-test", help="offline checks; no AEP, no device")
    sub.add_parser("list-remote", help="ls snapshot dirs on the device; skips files/")

    ps = sub.add_parser(
        "pull-snapshot", help="pull metadata+main+files list; not files/"
    )
    ps.add_argument("name", help="signal-backup-YYYY-MM-DD-HH-MM-SS")
    ps.add_argument("--dest", type=Path, required=True)

    pm = sub.add_parser("pull-media", help="pull one files/<aa>/<64-hex> blob")
    pm.add_argument("name", help="64-hex mediaName")
    pm.add_argument(
        "--dest-dir", type=Path, default=Path("/tmp/signal-backup-v2/media")
    )

    pd = sub.add_parser("decrypt", help="decrypt a local snapshot; counts + jsonl")
    pd.add_argument("--aep-file", type=Path, required=True)
    pd.add_argument("--snapshot", type=Path, required=True)
    pd.add_argument("--out", type=Path, default=None)
    pd.add_argument(
        "--bodies", action="store_true", help="include message text in jsonl"
    )
    pd.add_argument("--forward-secrecy-token-file", type=Path, default=None)

    pmedia = sub.add_parser(
        "decrypt-media", help="decrypt one pulled blob via snapshot localKey"
    )
    pmedia.add_argument("--aep-file", type=Path, required=True)
    pmedia.add_argument("--snapshot", type=Path, required=True)
    pmedia.add_argument("--name", required=True, help="64-hex mediaName")
    pmedia.add_argument("--blob", type=Path, required=True)
    pmedia.add_argument("--dest", type=Path, required=True)
    pmedia.add_argument("--forward-secrecy-token-file", type=Path, default=None)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "self-test":
        return cmd_self_test()
    if args.cmd == "list-remote":
        return cmd_list_remote()
    if args.cmd == "pull-snapshot":
        return cmd_pull_snapshot(args.name, args.dest)
    if args.cmd == "pull-media":
        return cmd_pull_media(args.name, args.dest_dir)
    if args.cmd == "decrypt":
        return cmd_decrypt(
            args.aep_file,
            args.snapshot,
            args.out,
            bodies=args.bodies,
            fs_token_path=args.forward_secrecy_token_file,
        )
    if args.cmd == "decrypt-media":
        return cmd_decrypt_media(
            args.aep_file,
            args.snapshot,
            args.name,
            args.blob,
            args.dest,
            args.forward_secrecy_token_file,
        )
    raise SystemExit(f"unknown command {args.cmd}")


if __name__ == "__main__":
    if hasattr(os, "umask"):
        os.umask(0o077)
    try:
        raise SystemExit(main())
    except AccountEntropyPoolError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2) from exc
