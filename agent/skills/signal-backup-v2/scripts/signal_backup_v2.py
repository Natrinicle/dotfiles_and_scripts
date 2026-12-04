#!/usr/bin/env python3
"""Signal Android backup-v2 local snapshots: decrypt, index, pull one blob.

Never prints the account entropy pool, derived keys, localKey, or message
bodies (unless decrypt --bodies). Own-device archives only.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import hmac
import html
import json
import os
import re
import shlex
import struct
import subprocess
import sys
import tarfile
import tempfile
import zlib
from collections import Counter
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import BinaryIO, TextIO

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
HTML_SPLIT_DEFAULT = 1000
EXT_BY_TYPE = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "image/heic": ".heic",
    "video/mp4": ".mp4",
    "video/quicktime": ".mov",
    "video/webm": ".webm",
    "video/mpeg": ".mpeg",
    "video/3gpp": ".3gp",
    "video/x-matroska": ".mkv",
    "audio/aac": ".aac",
    "audio/mpeg": ".mp3",
    "audio/ogg": ".ogg",
    "audio/wav": ".wav",
    "audio/mp4": ".m4a",
    "audio/x-m4a": ".m4a",
    "application/pdf": ".pdf",
    "text/plain": ".txt",
    "text/html": ".html",
    "application/zip": ".zip",
}
SLUG_RE = re.compile(r"[^A-Za-z0-9]+")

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


def utf8(raw: bytes | None) -> str:
    if not raw:
        return ""
    return raw.decode("utf-8", "replace")


def name_pair(msg: bytes | None) -> tuple[str, str]:
    if not msg:
        return "", ""
    mapped = field_map(msg)
    return utf8(first(mapped, 1)), utf8(first(mapped, 2))


def join_name(*parts: str) -> str:
    return " ".join(p.strip() for p in parts if p and p.strip())


def display_contact_name(rec: dict[str, str]) -> str:
    nick = join_name(rec.get("nicknameGiven", ""), rec.get("nicknameFamily", ""))
    if nick:
        return nick
    system = join_name(rec.get("systemGiven", ""), rec.get("systemFamily", ""))
    if system:
        return system
    profile = join_name(rec.get("profileGiven", ""), rec.get("profileFamily", ""))
    if profile:
        return profile
    shared = join_name(rec.get("sharedGiven", ""), rec.get("sharedFamily", ""))
    if shared:
        return shared
    if rec.get("systemNickname"):
        return rec["systemNickname"]
    return rec.get("name") or f"Contact {rec.get('id', '?')}"


def group_title(group_payload: bytes) -> str:
    snap = first(field_map(group_payload), 5)
    if snap is None:
        return ""
    title_blob = first(field_map(snap), 2)
    if title_blob is None:
        return ""
    return utf8(first(field_map(title_blob), 1))


def recipient_record(payload: bytes, self_name: str = "You") -> dict[str, object]:
    mapped = field_map(payload)
    rid = u64(first(mapped, 1) or b"\x00")
    dests = [field for field in mapped if field in RECIPIENT_DEST]
    dest = RECIPIENT_DEST[dests[0]] if dests else "unset"
    rec: dict[str, object] = {
        "id": rid,
        "dest": dest,
        "name": "",
        "profileGiven": "",
        "profileFamily": "",
        "nicknameGiven": "",
        "nicknameFamily": "",
        "systemGiven": "",
        "systemFamily": "",
        "systemNickname": "",
        "sharedGiven": "",
        "sharedFamily": "",
        "username": "",
        "e164Last4": "",
        "note": "",
        "blocked": False,
    }
    if dest == "contact":
        contact = field_map(first(mapped, 2) or b"")
        rec["username"] = utf8(first(contact, 3))
        e164_raw = first(contact, 4)
        if e164_raw:
            number = u64(e164_raw)
            rec["e164Last4"] = f"{number % 10000:04d}" if number else ""
        rec["blocked"] = bool(u64(first(contact, 5) or b"\x00"))
        rec["profileGiven"] = utf8(first(contact, 11))
        rec["profileFamily"] = utf8(first(contact, 12))
        rec["nicknameGiven"], rec["nicknameFamily"] = name_pair(first(contact, 16))
        rec["note"] = utf8(first(contact, 17))
        rec["systemGiven"] = utf8(first(contact, 18))
        rec["systemFamily"] = utf8(first(contact, 19))
        rec["systemNickname"] = utf8(first(contact, 20))
        rec["sharedGiven"], rec["sharedFamily"] = name_pair(first(contact, 24))
        rec["name"] = display_contact_name({k: str(v) for k, v in rec.items()})
    elif dest == "group":
        rec["name"] = group_title(first(mapped, 3) or b"") or f"Group {rid}"
    elif dest == "self":
        rec["name"] = self_name or "You"
    elif dest == "releaseNotes":
        rec["name"] = "Release Notes"
    elif dest == "distributionList":
        dist = field_map(first(mapped, 4) or b"")
        inner = first(dist, 3)
        rec["name"] = utf8(first(field_map(inner or b""), 1)) or "Distribution list"
    else:
        rec["name"] = dest
    return rec


def chat_record(payload: bytes) -> dict[str, int]:
    mapped = field_map(payload)
    return {
        "chatId": u64(first(mapped, 1) or b"\x00"),
        "recipientId": u64(first(mapped, 2) or b"\x00"),
    }


def standard_body(chat_item: bytes) -> str:
    item = first(field_map(chat_item), 11)
    if item is None:
        return ""
    text = first(field_map(item), 2)
    if text is None:
        return ""
    return utf8(first(field_map(text), 1))


def standard_quote_body(chat_item: bytes) -> str:
    item = first(field_map(chat_item), 11)
    if item is None:
        return ""
    quote = first(field_map(item), 1)
    if quote is None:
        return ""
    text = first(field_map(quote), 3)
    if text is None:
        return ""
    return utf8(first(field_map(text), 1))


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


def decrypt_attachment_bytes(
    blob: bytes, local_key: bytes, plaintext_size: int | None = None
) -> bytes:
    if len(local_key) != 64:
        raise ValueError("local key must be 64 bytes")
    if len(blob) < IV_SIZE + MAC_SIZE:
        raise MacMismatch("attachment blob is too short")
    aes_key, mac_key = local_key[:32], local_key[32:]
    body, mac = blob[:-MAC_SIZE], blob[-MAC_SIZE:]
    if not hmac.compare_digest(hmac.new(mac_key, body, hashlib.sha256).digest(), mac):
        raise MacMismatch("attachment MAC_FAIL")
    iv, ciphertext = body[:IV_SIZE], body[IV_SIZE:]
    decryptor = Cipher(algorithms.AES(aes_key), modes.CBC(iv)).decryptor()
    unpadder = _padding.PKCS7(128).unpadder()
    out = unpadder.update(decryptor.update(ciphertext))
    out += unpadder.update(decryptor.finalize()) + unpadder.finalize()
    if plaintext_size is not None:
        return out[:plaintext_size]
    return out


def decrypt_attachment_blob(
    path: Path, local_key: bytes, plaintext_size: int | None = None
) -> bytes:
    return decrypt_attachment_bytes(path.read_bytes(), local_key, plaintext_size)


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
        rec = {
            "id": "14",
            "profileGiven": "Ada Example",
            "profileFamily": "",
            "nicknameGiven": "",
            "nicknameFamily": "",
            "systemGiven": "",
            "systemFamily": "",
            "systemNickname": "",
            "sharedGiven": "",
            "sharedFamily": "",
            "name": "",
        }
        assert display_contact_name(rec) == "Ada Example"
        assert slug_name("Ada Example", 3) == "Ada_Example (_id3)"
        empty = Path(tempfile.mkstemp(prefix="sbv2-empty-")[1])
        empty.write_bytes(b"")
        assert media_plain_done(empty, 0) is False
        empty.write_bytes(b"abc")
        assert media_plain_done(empty, 3) is True
        assert media_plain_done(empty, 9) is False
        empty.unlink(missing_ok=True)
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
    chat_ids: set[int] | None = None,
    write_keys: Path | None = None,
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
    recipients_path = out / "recipients.jsonl"
    chats_path = out / "chats.jsonl"
    files_list_path = snapshot / "files"
    listed_names: list[str] = []
    if files_list_path.is_file():
        listed_names = parse_snapshot_files_list(files_list_path)
        names_path = out / "media-names.txt"
        names_path.write_text("\n".join(listed_names) + "\n", encoding="ascii")
        chmod_private_file(names_path)
    listed_set = set(listed_names)
    self_name = "You"
    recipients_by_id: dict[int, dict[str, object]] = {}
    chats_by_id: dict[int, dict[str, object]] = {}
    keys_handle: TextIO | None = None
    if write_keys is not None:
        chmod_private_dir(write_keys.parent)
        keys_handle = write_keys.open("w", encoding="ascii")

    try:
        with (
            messages_path.open("w", encoding="utf-8") as fh,
            attachments_path.open("w", encoding="utf-8") as afh,
            recipients_path.open("w", encoding="utf-8") as rfh,
            chats_path.open("w", encoding="utf-8") as cfh,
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
                if name == "account":
                    am = field_map(payload)
                    self_name = (
                        join_name(utf8(first(am, 4)), utf8(first(am, 5))) or "You"
                    )
                elif name == "recipient":
                    rec = recipient_record(payload, self_name=self_name)
                    recipients_by_id[int(rec["id"])] = rec
                    dest = str(rec["dest"])
                    recipient_counts[dest] += 1
                    rfh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                elif name == "chat":
                    chats += 1
                    chat = chat_record(payload)
                    rid = chat["recipientId"]
                    peer = recipients_by_id.get(rid, {})
                    row_chat = {
                        **chat,
                        "dest": peer.get("dest", ""),
                        "name": peer.get("name", ""),
                    }
                    chats_by_id[chat["chatId"]] = row_chat
                    cfh.write(json.dumps(row_chat, ensure_ascii=False) + "\n")
                elif name == "chatItem":
                    cm = field_map(payload)
                    chat_id = u64(first(cm, 1) or b"\x00")
                    if chat_ids is not None and chat_id not in chat_ids:
                        continue
                    kinds = [f for f in cm if f in CHATITEM_KIND]
                    kind = CHATITEM_KIND[kinds[0]] if kinds else "unset"
                    dirs = [f for f in cm if f in DIRECTION]
                    direction = DIRECTION[dirs[0]] if dirs else "unset"
                    chatitem_counts[kind] += 1
                    direction_counts[direction] += 1
                    body = standard_body(payload) if kind == "standardMessage" else ""
                    quote = (
                        standard_quote_body(payload)
                        if kind == "standardMessage"
                        else ""
                    )
                    body_chars += len(body)
                    if body:
                        standard_with_body += 1
                    date_sent = u64(first(cm, 3) or b"\x00")
                    att_names: list[str] = []
                    seen: set[str] = set()
                    for ptr in collect_chatitem_pointers(payload):
                        rec = locator_record(ptr)
                        if rec is None:
                            continue
                        key = str(rec["mediaName"])
                        if key in seen:
                            continue
                        seen.add(key)
                        local_key = rec.pop("localKey")
                        rec["chatId"] = chat_id
                        rec["dateSent"] = date_sent
                        rec["inSnapshotFilesList"] = key in listed_set
                        afh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        att_names.append(key)
                        attachment_count += 1
                        content_types[str(rec["contentType"] or "unset")] += 1
                        if keys_handle is not None:
                            keys_handle.write(
                                json.dumps(
                                    {
                                        "mediaName": key,
                                        "localKeyHex": local_key.hex(),
                                        "size": rec["size"],
                                        "contentType": rec["contentType"],
                                        "fileName": rec["fileName"],
                                    }
                                )
                                + "\n"
                            )
                    row = {
                        "chatId": chat_id,
                        "authorId": u64(first(cm, 2) or b"\x00"),
                        "dateSent": date_sent,
                        "direction": direction,
                        "kind": kind,
                        "bodyChars": len(body),
                        "quoteChars": len(quote),
                        "mediaNames": att_names,
                    }
                    if bodies:
                        row["body"] = body
                        if quote:
                            row["quote"] = quote
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    finally:
        if keys_handle is not None:
            keys_handle.close()
            chmod_private_file(write_keys)

    chmod_private_file(messages_path)
    chmod_private_file(attachments_path)
    chmod_private_file(recipients_path)
    chmod_private_file(chats_path)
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
        "recipientsJsonl": str(recipients_path),
        "chatsJsonl": str(chats_path),
        "bodiesWritten": bodies,
        "chatIdFilter": sorted(chat_ids) if chat_ids else None,
        "keysWritten": str(write_keys) if write_keys is not None else None,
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


def slug_name(name: str, chat_id: int) -> str:
    cleaned = SLUG_RE.sub("_", name).strip("_") or "chat"
    return f"{cleaned} (_id{chat_id})"


def media_ext(content_type: str, file_name: str) -> str:
    suffix = Path(file_name).suffix.lower() if file_name else ""
    if suffix and len(suffix) <= 8 and suffix.startswith("."):
        return suffix
    return EXT_BY_TYPE.get(content_type, ".bin")


def safe_media_filename(
    media_name: str, content_type: str, file_name: str, used: set[str]
) -> str:
    ext = media_ext(content_type, file_name)
    base = Path(file_name).stem if file_name else media_name[:16]
    base = SLUG_RE.sub("_", base).strip("_") or media_name[:16]
    candidate = f"{base}{ext}"
    if candidate not in used:
        used.add(candidate)
        return candidate
    candidate = f"{base}_{media_name[:12]}{ext}"
    used.add(candidate)
    return candidate


def utc_iso(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=UTC).strftime("%Y-%m-%d %H:%M:%S UTC")


def utc_day(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=UTC).strftime("%b %d, %Y")


HTML_CSS = """
:root {
  --bg: #f6f7f8;
  --panel: #ffffff;
  --in: #ffffff;
  --out: #3a76f0;
  --out-text: #ffffff;
  --text: #1a1d21;
  --muted: #667085;
  --line: #e4e7ec;
  --quote: #eef2f7;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 16px/1.45 system-ui, "Segoe UI", sans-serif;
}
header.page {
  position: sticky; top: 0; z-index: 2;
  background: var(--panel);
  border-bottom: 1px solid var(--line);
  padding: .75rem 1rem;
}
header.page h1 { font-size: 1.1rem; margin: 0; }
header.page p { margin: .25rem 0 0; color: var(--muted); font-size: .9rem; }
nav.pages { margin-top: .4rem; font-size: .85rem; }
nav.pages a { margin-right: .6rem; }
main.thread { max-width: 46rem; margin: 1rem auto; padding: 0 1rem 3rem; }
.msg {
  max-width: 36rem;
  padding: .65rem .9rem;
  border-radius: 1.05rem;
  margin: .4rem 0;
  box-shadow: 0 1px 1px rgb(16 24 40 / 6%);
  overflow-wrap: anywhere;
}
.msg-incoming { background: var(--in); margin-right: auto; border: 1px solid var(--line); }
.msg-outgoing { background: var(--out); color: var(--out-text); margin-left: auto; }
.msg-outgoing .msg-data { color: #d7e4ff; }
.msg-status, .deleted-msg {
  margin: .4rem auto; text-align: center; background: transparent;
  color: var(--muted); box-shadow: none; font-size: .9rem;
}
.msg-date-change {
  margin: 1rem auto .5rem; text-align: center; background: transparent;
  color: var(--muted); box-shadow: none; font-size: .85rem;
}
.msg-data { display: block; margin-top: .35rem; font-size: .75rem; color: var(--muted); }
.quote {
  background: var(--quote); color: var(--text);
  border-left: 3px solid var(--out);
  padding: .35rem .6rem; margin: 0 0 .45rem; border-radius: .3rem;
  font-size: .9rem;
}
.msg-outgoing .quote { background: rgb(255 255 255 / 16%); color: var(--out-text); border-left-color: #fff; }
.msg-img-container img { max-width: 100%; height: auto; border-radius: .5rem; display: block; }
.msg-vid-container video, .msg-vid-container audio { max-width: 100%; display: block; }
a.att-dl { color: inherit; }
.conversation-list { max-width: 40rem; margin: 1.5rem auto; padding: 0 1rem; }
.conversation-list-item {
  display: block; background: var(--panel); border: 1px solid var(--line);
  border-radius: .75rem; padding: .9rem 1rem; margin: .6rem 0;
  text-decoration: none; color: inherit;
}
@media print {
  header.page { position: static; }
  .msg { box-shadow: none; }
}
""".strip()


def write_html_page(
    path: Path,
    title: str,
    subtitle: str,
    nav: str,
    body: str,
) -> None:
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{HTML_CSS}</style>
</head>
<body>
<header class="page">
<h1>{html.escape(title)}</h1>
<p>{html.escape(subtitle)}</p>
<nav class="pages">{nav}</nav>
</header>
{body}
</body>
</html>
"""
    path.write_text(doc, encoding="utf-8")
    chmod_private_file(path)


def attachment_markup(
    media_name: str,
    lookup: dict[str, dict[str, str]],
) -> str:
    rec = lookup.get(media_name)
    if rec is None:
        return f'<div class="attachment-unknown-type">missing {html.escape(media_name[:12])}</div>'
    rel = rec["rel"]
    ctype = rec.get("contentType") or ""
    name = rec.get("fileName") or rel
    src = html.escape(rel, quote=True)
    if ctype.startswith("image/"):
        return f'<div class="msg-img-container"><a href="{src}"><img src="{src}" alt="{html.escape(name)}"></a></div>'
    if ctype.startswith("video/"):
        return (
            f'<div class="msg-vid-container"><video controls src="{src}"></video>'
            f'<div><a class="att-dl" href="{src}">{html.escape(name)}</a></div></div>'
        )
    if ctype.startswith("audio/"):
        return (
            f'<div class="msg-vid-container"><audio controls src="{src}"></audio>'
            f'<div><a class="att-dl" href="{src}">{html.escape(name)}</a></div></div>'
        )
    return f'<div class="attachment-unknown-type"><a class="att-dl" href="{src}">{html.escape(name)}</a></div>'


def cmd_export_html(
    extract: Path,
    out_dir: Path,
    *,
    chat_id: int,
    split: int,
    media_dir: Path | None,
) -> int:
    recipients = {}
    with (extract / "recipients.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            recipients[int(row["id"])] = row
    chats = {}
    with (extract / "chats.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            chats[int(row["chatId"])] = row
    if chat_id not in chats:
        raise SystemExit(f"chat {chat_id} not in {extract / 'chats.jsonl'}")
    chat = chats[chat_id]
    title = str(chat.get("name") or f"chat {chat_id}")
    messages: list[dict[str, object]] = []
    with (extract / "messages.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if int(row["chatId"]) == chat_id:
                messages.append(row)
    attachments: dict[str, dict[str, object]] = {}
    att_path = extract / "attachments.jsonl"
    if att_path.is_file():
        with att_path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                if int(row["chatId"]) == chat_id:
                    attachments[str(row["mediaName"])] = row

    thread_dir = out_dir / slug_name(title, chat_id)
    media_out = thread_dir / "media"
    chmod_private_dir(thread_dir)
    chmod_private_dir(media_out)
    used_names: set[str] = set()
    media_lookup: dict[str, dict[str, str]] = {}
    if media_dir is not None and media_dir.is_dir():
        by_stem = {p.name: p for p in media_dir.iterdir() if p.is_file()}
        for media_name, rec in attachments.items():
            src = by_stem.get(media_name)
            if src is None:
                continue
            dest_name = safe_media_filename(
                media_name,
                str(rec.get("contentType") or ""),
                str(rec.get("fileName") or ""),
                used_names,
            )
            dest = media_out / dest_name
            if not dest.exists():
                try:
                    os.link(src, dest)
                except OSError:
                    dest.write_bytes(src.read_bytes())
                chmod_private_file(dest)
            media_lookup[media_name] = {
                "rel": f"media/{dest_name}",
                "contentType": str(rec.get("contentType") or ""),
                "fileName": str(rec.get("fileName") or dest_name),
            }

    pages: list[list[dict[str, object]]] = []
    if split <= 0:
        pages = [messages]
    else:
        for index in range(0, len(messages), split):
            pages.append(messages[index : index + split])
    if not pages:
        pages = [[]]

    nav_links = []
    for index, page in enumerate(pages):
        fname = (
            "index.html" if index == 0 else f"{slug_name(title, chat_id)}_{index}.html"
        )
        label = f"p{index + 1}"
        if page:
            label += f" {utc_day(int(page[0]['dateSent']))}"
        nav_links.append((fname, label))

    for index, page in enumerate(pages):
        nav = " ".join(
            f'<a href="{html.escape(fname, quote=True)}">{html.escape(label)}</a>'
            for fname, label in nav_links
        )
        chunks = ['<main class="thread">']
        last_day = ""
        for msg in page:
            day = utc_day(int(msg["dateSent"]))
            if day != last_day:
                chunks.append(
                    f'<div class="msg msg-date-change">{html.escape(day)}</div>'
                )
                last_day = day
            kind = str(msg.get("kind") or "")
            direction = str(msg.get("direction") or "")
            if kind in {"updateMessage", "remoteDeletedMessage", "adminDeletedMessage"}:
                cls = (
                    "msg msg-status deleted-msg"
                    if "deleted" in kind.lower()
                    else "msg msg-status"
                )
                label = "Update" if kind == "updateMessage" else "Deleted"
                chunks.append(
                    f'<div class="{cls}">{html.escape(label)}'
                    f'<span class="msg-data">{html.escape(utc_iso(int(msg["dateSent"])))}</span></div>'
                )
                continue
            bubble = "msg-outgoing" if direction == "outgoing" else "msg-incoming"
            inner = []
            quote = str(msg.get("quote") or "")
            if quote:
                inner.append(f'<div class="quote">{html.escape(quote)}</div>')
            body = str(msg.get("body") or "")
            if body:
                inner.append(html.escape(body).replace("\n", "<br>\n"))
            for media_name in msg.get("mediaNames") or []:
                inner.append(attachment_markup(str(media_name), media_lookup))
            if not inner:
                inner.append(html.escape(kind))
            inner.append(
                f'<span class="msg-data">{html.escape(utc_iso(int(msg["dateSent"])))}</span>'
            )
            chunks.append(f'<div class="msg {bubble}">' + "".join(inner) + "</div>")
        chunks.append("</main>")
        fname = nav_links[index][0]
        first_ms = int(page[0]["dateSent"]) if page else 0
        last_ms = int(page[-1]["dateSent"]) if page else 0
        subtitle = f"{len(page)} messages" + (
            f" · {utc_iso(first_ms)} – {utc_iso(last_ms)}" if page else ""
        )
        write_html_page(thread_dir / fname, title, subtitle, nav, "\n".join(chunks))

    index_items = [
        (
            f'<a class="conversation-list-item" href="{html.escape(slug_name(title, chat_id) + "/" + nav_links[0][0], quote=True)}">'
            f"<strong>{html.escape(title)}</strong><br>"
            f"{len(messages)} items · chat {chat_id}</a>"
        )
    ]
    chmod_private_dir(out_dir)
    write_html_page(
        out_dir / "index.html",
        "Signal HTML export",
        f"{title} · times are UTC",
        "",
        '<div class="conversation-list">' + "".join(index_items) + "</div>",
    )
    print(
        json.dumps(
            {
                "html": str(out_dir / "index.html"),
                "threadDir": str(thread_dir),
                "pages": len(pages),
                "messages": len(messages),
                "mediaLinked": len(media_lookup),
            }
        )
    )
    return 0


def load_attachment_keys(keys_path: Path) -> dict[str, dict[str, object]]:
    out: dict[str, dict[str, object]] = {}
    with keys_path.open(encoding="ascii") as handle:
        for line in handle:
            rec = json.loads(line)
            out[str(rec["mediaName"])] = rec
    return out


def media_plain_done(dest: Path, expected: object) -> bool:
    if not dest.is_file() or dest.stat().st_size == 0:
        return False
    if expected is None:
        return True
    try:
        return dest.stat().st_size == int(expected)
    except (TypeError, ValueError):
        return dest.stat().st_size > 0


def _write_progress(path: Path | None, payload: dict[str, object]) -> None:
    if path is None:
        return
    chmod_private_dir(path.parent)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    chmod_private_file(tmp)
    tmp.replace(path)


def _plain_size(rec: dict[str, object]) -> int | None:
    size = rec.get("size")
    try:
        value = int(size)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return value if value > 0 else None


def _adb_tar_decrypt_batch(
    rels: list[str],
    key_map: dict[str, dict[str, object]],
    dest_dir: Path,
    remote_list: str,
) -> dict[str, int]:
    decrypted = failed_mac = missing_key = missing_member = 0
    bytes_plain = 0
    list_path = dest_dir / ".remote-names.txt"
    list_path.write_text("\n".join(rels) + "\n", encoding="ascii")
    chmod_private_file(list_path)
    proc = run_adb(["push", str(list_path), remote_list], capture=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr or proc.stdout or "adb push list failed")
    root = remote_root()
    tar_cmd = f"tar -C {shlex.quote(root)} -cf - -T {shlex.quote(remote_list)}"
    err_path = dest_dir / ".adb-tar.err"
    with (
        err_path.open("wb") as errf,
        subprocess.Popen(
            [*adb_cmd(), "exec-out", tar_cmd],
            stdout=subprocess.PIPE,
            stderr=errf,
        ) as proc,
    ):
        assert proc.stdout is not None
        try:
            with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
                for member in archive:
                    handle = archive.extractfile(member)
                    if handle is None:
                        missing_member += 1
                        continue
                    name = Path(member.name).name
                    rec = key_map.get(name)
                    blob = handle.read()
                    if rec is None:
                        missing_key += 1
                        continue
                    try:
                        plaintext = decrypt_attachment_bytes(
                            blob,
                            bytes.fromhex(str(rec["localKeyHex"])),
                            _plain_size(rec),
                        )
                    except (MacMismatch, ValueError):
                        failed_mac += 1
                        continue
                    dest = dest_dir / name
                    dest.write_bytes(plaintext)
                    chmod_private_file(dest)
                    decrypted += 1
                    bytes_plain += len(plaintext)
        except tarfile.ReadError as exc:
            proc.wait()
            err = err_path.read_bytes()[-2000:].decode("utf-8", "replace")
            raise RuntimeError(f"tar stream failed: {exc} {err}") from exc
        rc = proc.wait()
        if rc != 0 and decrypted == 0:
            err = err_path.read_bytes()[-2000:].decode("utf-8", "replace")
            raise RuntimeError(f"adb exec-out tar failed rc={rc} {err}")
    list_path.unlink(missing_ok=True)
    return {
        "decrypted": decrypted,
        "failedMac": failed_mac,
        "missingKey": missing_key,
        "missingMember": missing_member,
        "bytesPlain": bytes_plain,
    }


def cmd_pull_media_decrypt(
    keys_path: Path,
    dest_dir: Path,
    *,
    batch_size: int = 100,
    progress_path: Path | None = None,
) -> dict[str, int]:
    """Stream adb tar members, decrypt in memory, write plaintext only."""
    chmod_private_dir(dest_dir)
    key_map = load_attachment_keys(keys_path)
    wanted = [name for name in key_map if len(name) == 64]
    remote_list = "/sdcard/Download/signal-backup-v2-media.list"
    decrypted = failed_mac = missing_key = missing_member = tar_errors = 0
    bytes_plain = 0
    already = sum(
        1
        for name in wanted
        if media_plain_done(dest_dir / name, key_map[name].get("size"))
    )
    skip: set[str] = set()
    started = datetime.now(tz=UTC).isoformat()

    def remaining() -> list[str]:
        out: list[str] = []
        for name in wanted:
            if name in skip:
                continue
            if media_plain_done(dest_dir / name, key_map[name].get("size")):
                continue
            out.append(name)
        return out

    def progress(status: str, extra: dict[str, object] | None = None) -> dict[str, int]:
        left = remaining()
        payload: dict[str, object] = {
            "status": status,
            "wanted": len(wanted),
            "already": already,
            "decrypted": decrypted,
            "failedMac": failed_mac,
            "missingKey": missing_key,
            "missingMember": missing_member,
            "tarErrors": tar_errors,
            "skipped": len(skip),
            "bytesPlain": bytes_plain,
            "remaining": len(left),
            "startedUtc": started,
            "updatedUtc": datetime.now(tz=UTC).isoformat(),
        }
        if extra:
            payload.update(extra)
        _write_progress(progress_path, payload)
        return {k: int(v) for k, v in payload.items() if isinstance(v, int)}

    size = max(1, batch_size)
    try:
        while True:
            left = remaining()
            if not left:
                break
            batch = left[:size]
            rels = [f"files/{name[:2]}/{name}" for name in batch]
            try:
                stats = _adb_tar_decrypt_batch(rels, key_map, dest_dir, remote_list)
            except RuntimeError as exc:
                tar_errors += 1
                if len(batch) == 1:
                    skip.add(batch[0])
                    progress("running", {"lastError": str(exc)[:300]})
                    continue
                size = max(1, len(batch) // 2)
                progress("running", {"lastError": str(exc)[:300], "batchSize": size})
                continue
            decrypted += stats["decrypted"]
            failed_mac += stats["failedMac"]
            missing_key += stats["missingKey"]
            missing_member += stats["missingMember"]
            bytes_plain += stats["bytesPlain"]
            if stats["decrypted"] == 0 and len(batch) == 1:
                skip.add(batch[0])
            elif stats["decrypted"] == 0 and len(batch) > 1:
                size = max(1, len(batch) // 2)
            else:
                size = max(size, batch_size)
            progress("running", {"batchSize": size})
            print(
                json.dumps(
                    {
                        "batchDecrypted": stats["decrypted"],
                        "totalDecrypted": decrypted,
                        "remaining": len(remaining()),
                        "bytesPlain": bytes_plain,
                    }
                ),
                flush=True,
            )
    except Exception:
        progress("failed")
        raise
    finally:
        run_adb(["shell", f"rm -f -- {shlex.quote(remote_list)}"], capture=True)
    result = progress("done")
    print(json.dumps({"mediaDecrypt": result}))
    return result


def cmd_pull_media_tar(names: list[str], dest_dir: Path) -> dict[str, int]:
    """Pull ciphertext blobs. Prefer pull-media-decrypt when disk is tight."""
    chmod_private_dir(dest_dir)
    unique = sorted(set(names))
    rels = [f"files/{name[:2]}/{name}" for name in unique if len(name) == 64]
    list_path = dest_dir / "remote-names.txt"
    list_path.write_text("\n".join(rels) + "\n", encoding="ascii")
    chmod_private_file(list_path)
    remote_list = "/sdcard/Download/signal-backup-v2-media.list"
    proc = run_adb(["push", str(list_path), remote_list], capture=True)
    if proc.returncode != 0:
        raise SystemExit(proc.stderr or proc.stdout or "adb push list failed")
    root = remote_root()
    tar_cmd = f"tar -C {shlex.quote(root)} -cf - -T {shlex.quote(remote_list)}"
    pulled = 0
    missing = 0
    with subprocess.Popen(
        [*adb_cmd(), "exec-out", tar_cmd],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as proc:
        assert proc.stdout is not None
        try:
            with tarfile.open(fileobj=proc.stdout, mode="r|") as archive:
                for member in archive:
                    handle = archive.extractfile(member)
                    if handle is None:
                        missing += 1
                        continue
                    data = handle.read()
                    name = Path(member.name).name
                    dest = dest_dir / name
                    dest.write_bytes(data)
                    chmod_private_file(dest)
                    pulled += 1
        except tarfile.ReadError as exc:
            stderr = (
                proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
            )
            raise SystemExit(f"tar stream failed: {exc} {stderr}") from exc
        rc = proc.wait()
        if rc != 0 and pulled == 0:
            stderr = (
                proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
            )
            raise SystemExit(f"adb exec-out tar failed rc={rc} {stderr}")
    run_adb(["shell", f"rm -f -- {shlex.quote(remote_list)}"], capture=True)
    return {"pulled": pulled, "listed": len(rels), "missing": missing}


def cmd_decrypt_media_dir(
    keys_path: Path,
    blobs_dir: Path,
    dest_dir: Path,
) -> dict[str, int]:
    chmod_private_dir(dest_dir)
    ok = fail = skip = 0
    with keys_path.open(encoding="ascii") as handle:
        for line in handle:
            rec = json.loads(line)
            name = rec["mediaName"]
            blob = blobs_dir / name
            if not blob.is_file():
                skip += 1
                continue
            dest = dest_dir / name
            if dest.is_file() and dest.stat().st_size:
                skip += 1
                continue
            try:
                plaintext = decrypt_attachment_bytes(
                    blob.read_bytes(),
                    bytes.fromhex(rec["localKeyHex"]),
                    rec.get("size") or None,
                )
            except (MacMismatch, ValueError):
                fail += 1
                continue
            dest.write_bytes(plaintext)
            chmod_private_file(dest)
            ok += 1
    return {"decrypted": ok, "failed": fail, "skipped": skip}


def cmd_export_thread(
    aep_path: Path,
    snapshot: Path,
    out_dir: Path,
    *,
    chat_id: int,
    fs_token_path: Path | None,
    split: int,
    pull_media: bool,
) -> int:
    chmod_private_dir(out_dir)
    extract = out_dir / "extract"
    runtime = Path(os.environ.get("XDG_RUNTIME_DIR") or "/dev/shm")
    keys_path = runtime / f"signal-backup-v2-keys-{os.getpid()}.jsonl"
    rc = cmd_decrypt(
        aep_path,
        snapshot,
        extract,
        bodies=True,
        fs_token_path=fs_token_path,
        chat_ids={chat_id},
        write_keys=keys_path,
    )
    if rc != 0:
        return rc
    media_plain = out_dir / "media-plain"
    if pull_media:
        progress = runtime / f"signal-backup-v2-media-progress-{os.getpid()}.json"
        decrypted = cmd_pull_media_decrypt(
            keys_path,
            media_plain,
            progress_path=progress,
        )
        print(json.dumps({"mediaDecrypt": decrypted}))
    html_dir = out_dir / "html"
    cmd_export_html(
        extract,
        html_dir,
        chat_id=chat_id,
        split=split,
        media_dir=media_plain if media_plain.is_dir() else None,
    )
    timeline_path = out_dir / "timeline.csv"
    with timeline_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "utc",
                "dateSentMs",
                "direction",
                "kind",
                "bodyChars",
                "mediaCount",
                "body",
            ]
        )
        with (extract / "messages.jsonl").open(encoding="utf-8") as rows:
            for line in rows:
                row = json.loads(line)
                writer.writerow(
                    [
                        utc_iso(int(row["dateSent"])),
                        row["dateSent"],
                        row.get("direction", ""),
                        row.get("kind", ""),
                        row.get("bodyChars", 0),
                        len(row.get("mediaNames") or []),
                        row.get("body", ""),
                    ]
                )
    chmod_private_file(timeline_path)
    if media_plain.is_dir():
        for leftover in media_plain.glob("*"):
            if leftover.is_file():
                leftover.unlink()
        media_plain.rmdir()
    try:
        if keys_path.is_file():
            keys_path.write_bytes(b"\x00" * keys_path.stat().st_size)
            keys_path.unlink()
    except OSError:
        pass
    readme = out_dir / "README.txt"
    readme.write_text(
        "Own-device Signal backup-v2 HTML export.\n"
        f"chatId={chat_id}\n"
        "Times in the HTML are UTC.\n"
        "extract/messages.jsonl is mode 0600 and includes message text.\n"
        "Do not copy the AEP or attachment keys into this folder.\n",
        encoding="utf-8",
    )
    chmod_private_file(readme)
    print(json.dumps({"export": str(out_dir), "html": str(html_dir / "index.html")}))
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
    pd.add_argument("--chat-id", type=int, action="append", dest="chat_ids")
    pd.add_argument(
        "--write-keys",
        type=Path,
        default=None,
        help="0600 jsonl of mediaName+localKeyHex; keep out of the export tree",
    )

    ph = sub.add_parser("export-html", help="HTML pages from a decrypt extract")
    ph.add_argument("--extract", type=Path, required=True)
    ph.add_argument("--out", type=Path, required=True)
    ph.add_argument("--chat-id", type=int, required=True)
    ph.add_argument("--split", type=int, default=HTML_SPLIT_DEFAULT)
    ph.add_argument("--media-dir", type=Path, default=None)

    pmd = sub.add_parser(
        "pull-media-decrypt",
        help="stream adb tar members and write plaintext only",
    )
    pmd.add_argument("--keys", type=Path, required=True)
    pmd.add_argument("--dest", type=Path, required=True)
    pmd.add_argument("--batch-size", type=int, default=100)
    pmd.add_argument("--progress", type=Path, default=None)

    pt = sub.add_parser(
        "export-thread",
        help="decrypt one chat with bodies, pull media, write HTML",
    )
    pt.add_argument("--aep-file", type=Path, required=True)
    pt.add_argument("--snapshot", type=Path, required=True)
    pt.add_argument("--out", type=Path, required=True)
    pt.add_argument("--chat-id", type=int, required=True)
    pt.add_argument("--split", type=int, default=HTML_SPLIT_DEFAULT)
    pt.add_argument("--forward-secrecy-token-file", type=Path, default=None)
    pt.add_argument(
        "--no-media",
        action="store_true",
        help="skip adb media pull; HTML still lists missing files",
    )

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
            chat_ids=set(args.chat_ids) if args.chat_ids else None,
            write_keys=args.write_keys,
        )
    if args.cmd == "export-html":
        return cmd_export_html(
            args.extract,
            args.out,
            chat_id=args.chat_id,
            split=args.split,
            media_dir=args.media_dir,
        )
    if args.cmd == "pull-media-decrypt":
        cmd_pull_media_decrypt(
            args.keys,
            args.dest,
            batch_size=args.batch_size,
            progress_path=args.progress,
        )
        return 0
    if args.cmd == "export-thread":
        return cmd_export_thread(
            args.aep_file,
            args.snapshot,
            args.out,
            chat_id=args.chat_id,
            fs_token_path=args.forward_secrecy_token_file,
            split=args.split,
            pull_media=not args.no_media,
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
