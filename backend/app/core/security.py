"""PBKDF2 parola özetleme ve HMAC imzalı oturum belirteci."""
import base64
import hashlib
import hmac
import json
import secrets
import time

from app.core.config import settings

_ALGORITHM = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    iterations = settings.pbkdf2_iterations
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"{_ALGORITHM}${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, iterations, salt_hex, digest_hex = stored.split("$")
        if algorithm != _ALGORITHM:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
    except ValueError:
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)


def _encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sign(payload: str) -> str:
    return _encode(hmac.new(settings.secret_key.encode(), payload.encode(), hashlib.sha256).digest())


def create_token(user_id: int) -> str:
    body = {"sub": user_id, "exp": int(time.time()) + settings.token_ttl_seconds}
    payload = _encode(json.dumps(body).encode())
    return f"{payload}.{_sign(payload)}"


def read_token(token: str) -> int | None:
    """Belirteç geçerliyse kullanıcı kimliğini, değilse None döndürür."""
    try:
        payload, signature = token.split(".")
        if not hmac.compare_digest(signature.encode(), _sign(payload).encode()):
            return None
        body = json.loads(_decode(payload))
        return int(body["sub"]) if body["exp"] > time.time() else None
    except (ValueError, KeyError, TypeError):
        return None
