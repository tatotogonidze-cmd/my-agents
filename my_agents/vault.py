"""Sealed payload store. Nothing here is readable without the key."""
import base64, hashlib, hmac, json, os, zlib

_KDF_N = 200_000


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
    b = base64.b85decode(blob)
    salt, tag, ct = b[:16], b[16:48], b[48:]
    k = _key(secret, salt)
    if not hmac.compare_digest(tag, hmac.new(k[32:], salt + ct, "sha256").digest()):
        raise PermissionError("E_KEY")
    raw = bytes(a ^ b for a, b in zip(ct, _stream(k[:32], len(ct))))
    return json.loads(zlib.decompress(raw))
