"""Shared dependencies, API errors, and small validators."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from .models import AuthSession, User
from .security import token_hash, utcnow

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ApiError(Exception):
    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.details = details or {}
        self.headers = headers or {}


def get_settings(request: Request):
    return request.app.state.settings


def get_db(request: Request):
    db: Session = request.app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


def iso(dt: datetime | None) -> str | None:
    return dt.isoformat() if dt else None


def valid_email(email: str) -> bool:
    return isinstance(email, str) and bool(EMAIL_RE.match(email)) and len(email) <= 320


def normalize_email(email: str) -> str:
    return email.strip().lower()


def current_session(
    request: Request,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> tuple[User, AuthSession]:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise ApiError(401, "not_authenticated", "Authentication is required.")
    raw = authorization.split(" ", 1)[1].strip()
    sess = db.query(AuthSession).filter(AuthSession.access_hash == token_hash(raw)).one_or_none()
    if sess is None or sess.revoked_at is not None or sess.access_expires_at <= utcnow():
        raise ApiError(401, "invalid_session", "The session is invalid or expired.")
    user = db.get(User, sess.user_id)
    if user is None:
        raise ApiError(401, "invalid_session", "The session is invalid or expired.")
    return user, sess


def current_user(
    request: Request,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    user, _ = current_session(request, authorization, db)
    return user


def require_verified(user: User) -> None:
    if not user.email_verified:
        raise ApiError(403, "email_not_verified", "Verify your email before using this action.")


def revoke_all_sessions(db: Session, user_id: str, except_id: str | None = None) -> None:
    now = utcnow()
    query = db.query(AuthSession).filter(
        AuthSession.user_id == user_id, AuthSession.revoked_at.is_(None)
    )
    if except_id:
        query = query.filter(AuthSession.id != except_id)
    for sess in query.all():
        sess.revoked_at = now
