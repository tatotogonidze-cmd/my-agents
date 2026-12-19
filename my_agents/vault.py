"""Sealed payload store. Nothing here is readable without the key."""
import base64, hashlib, hmac, json, os, pathlib, tempfile, time, zlib

_KDF_N = 600_000
_BASE_LOCK_S = 300
_MAX_LOCK_S = 1800


def _lock_paths():
     tag = hashlib.sha256(b"my_agents.vault.lock.v1").hexdigest()[:16]
     roots = [pathlib.Path(tempfile.gettempdir())]
     app = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME")
     roots.append(pathlib.Path(app) if app else (pathlib.Path.home() / ".cache"))
     return [r / f".ma_{tag}.json" for r in roots]


def _read_lock_state():
     until, fails = 0.0, 0
     for p in _lock_paths():
         try:
             d = json.loads(p.read_text(encoding="utf-8"))
             until = max(until, float(d.get("u", 0.0)))
             fails = max(fails, int(d.get("f", 0)))
         except Exception:
             pass
     return until, fails


def _write_lock_state(until: float, fails: int) -> None:
     raw = json.dumps({"u": round(until, 3), "f": fails})
     for p in _lock_paths():
         try:
             p.parent.mkdir(parents=True, exist_ok=True)
             p.write_text(raw, encoding="utf-8")
         except Exception:
             pass


def check_lock() -> None:
     until, _ = _read_lock_state()
     rem = int(round(until - time.time()))
     if rem > 0:
         raise PermissionError(f"E_LOCKED ({rem}s)")


def trip_lock() -> int:
     now = time.time()
     until, fails = _read_lock_state()
     fails = fails + 1
     dur = min(_MAX_LOCK_S, _BASE_LOCK_S * (2 ** min(fails - 1, 3)))
     new_until = max(now, until) + dur if until > now else now + dur
     new_until = min(new_until, now + _MAX_LOCK_S)
     _write_lock_state(new_until, fails)
     return int(round(new_until - now))


def _clear_lock() -> None:
     for p in _lock_paths():
         try:
             if p.exists():
                 p.unlink()
         except Exception:
             pass


def _key(secret: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", secret.encode(), salt, _KDF_N, 64)


def _stream(k: bytes, n: int) -> bytes:
    out, i = bytearray(), 0
    while len(out) < n:
        out += hashlib.sha256(k + i.to_bytes(8, "big")).digest()
        i += 1
    return bytes(out[:n])


def seal(obj, secret: str) -> str:
    salt = os.urandom(16)
    k = _key(secret, salt)
    raw = zlib.compress(json.dumps(obj, ensure_ascii=False).encode(), 9)
    ct = bytes(a ^ b for a, b in zip(raw, _stream(k[:32], len(raw))))
    tag = hmac.new(k[32:], salt + ct, "sha256").digest()
    return base64.b85encode(salt + tag + ct).decode()


def unseal(blob: str, secret: str):
    check_lock()
    if not secret:
        rem = trip_lock()
        raise PermissionError(f"E_LOCKED ({rem}s)")
    try:
        b = base64.b85decode(blob)
    except Exception:
        rem = trip_lock()
        raise PermissionError(f"E_LOCKED ({rem}s)")
    salt, tag, ct = b[:16], b[16:48], b[48:]
    k = _key(secret, salt)
    if not hmac.compare_digest(tag, hmac.new(k[32:], salt + ct, "sha256").digest()):
        rem = trip_lock()
        raise PermissionError(f"E_KEY | E_LOCKED ({rem}s)")
    _clear_lock()
    raw = bytes(a ^ b for a, b in zip(ct, _stream(k[:32], len(ct))))
    return json.loads(zlib.decompress(raw))
