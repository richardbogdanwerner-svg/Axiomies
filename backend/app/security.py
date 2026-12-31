"""Password, token, and email helpers."""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timezone


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return "scrypt$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(digest).decode()


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, salt_b64, digest_b64 = stored.split("$")
    except ValueError:
        return False
    if scheme != "scrypt":
        return False
    salt = base64.b64decode(salt_b64)
    expected = base64.b64decode(digest_b64)
    actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return hmac.compare_digest(actual, expected)


def password_problem(password: str) -> str | None:
    """Return a specific reason code when a password is rejected (ACC-01)."""
    if not isinstance(password, str) or len(password) < 10:
        return "too_short"
    if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        return "needs_letter_and_number"
    return None


def new_token() -> str:
    return secrets.token_urlsafe(32)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EmailSender:
    """Interface for the OPEN-07 email provider (not selected yet)."""

    def send(self, to: str, kind: str, token: str) -> None:  # pragma: no cover - interface
        raise NotImplementedError


class MemoryEmailSender(EmailSender):
    """Test/dev sender. Records messages in memory and never logs secrets."""

    def __init__(self) -> None:
        self.outbox: list[dict] = []

    def send(self, to: str, kind: str, token: str) -> None:
        self.outbox.append({"to": to, "kind": kind, "token": token})

    def last_for(self, to: str, kind: str) -> str | None:
        for item in reversed(self.outbox):
            if item["to"] == to and item["kind"] == kind:
                return item["token"]
        return None
