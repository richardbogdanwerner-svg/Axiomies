"""Authentication endpoints (API contract section 3)."""
from __future__ import annotations

from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .deps import (
    ApiError,
    current_session,
    get_db,
    normalize_email,
    revoke_all_sessions,
    valid_email,
)
from .models import AuthSession, EmailToken, UsedRefreshToken, User
from .security import (
    hash_password,
    new_token,
    password_problem,
    token_hash,
    utcnow,
    verify_password,
)

router = APIRouter(prefix="/v1/auth", tags=["auth"])

# Used to keep sign-in timing similar when the email does not exist.
_DUMMY_HASH = hash_password("not-a-real-password-1")


class SignupBody(BaseModel):
    email: str
    password: str
    password_confirmation: str
    locale: str | None = None


class TokenBody(BaseModel):
    token: str


class EmailBody(BaseModel):
    email: str


class SigninBody(BaseModel):
    email: str
    password: str


class RefreshBody(BaseModel):
    refresh_token: str


class ResetConfirmBody(BaseModel):
    token: str
    new_password: str


def issue_tokens(db: Session, settings, sess: AuthSession) -> dict[str, Any]:
    now = utcnow()
    access = new_token()
    refresh = new_token()
    sess.access_hash = token_hash(access)
    sess.refresh_hash = token_hash(refresh)
    sess.access_expires_at = now + timedelta(minutes=settings.access_ttl_minutes)
    sess.refresh_expires_at = now + timedelta(days=settings.refresh_ttl_days)
    sess.revoked_at = None
    db.flush()
    return {
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "bearer",
        "expires_in": settings.access_ttl_minutes * 60,
    }


def send_email_token(db: Session, request: Request, user: User, kind: str, settings) -> str:
    raw = new_token()
    db.add(
        EmailToken(
            user_id=user.id,
            kind=kind,
            token_hash=token_hash(raw),
            expires_at=utcnow() + timedelta(minutes=settings.email_token_ttl_minutes),
        )
    )
    request.app.state.email_sender.send(user.email, kind, raw)
    return raw


@router.post("/signup", status_code=201)
def signup(body: SignupBody, request: Request, db: Session = Depends(get_db)):
    settings = request.app.state.settings
    email = normalize_email(body.email)
    if not valid_email(email):
        raise ApiError(422, "invalid_email", "Enter a valid email address.")
    if body.password != body.password_confirmation:
        raise ApiError(422, "password_mismatch", "The passwords do not match.")
    problem = password_problem(body.password)
    if problem:
        raise ApiError(422, "weak_password", "The password is too weak.", {"reason": problem})
    if db.query(User).filter(User.email == email).one_or_none():
        raise ApiError(409, "email_in_use", "This email cannot be used.")
    user = User(
        email=email,
        password_hash=hash_password(body.password),
        locale=(body.locale or "id") if (body.locale in ("id", "en")) else "id",
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        # Two concurrent signups with the same email: the unique constraint picks one.
        db.rollback()
        raise ApiError(409, "email_in_use", "This email cannot be used.")
    send_email_token(db, request, user, "verify", settings)
    db.commit()
    return {"user_id": user.id, "verification_required": True}


@router.post("/verify-email")
def verify_email(body: TokenBody, db: Session = Depends(get_db)):
    token = (
        db.query(EmailToken)
        .filter(EmailToken.token_hash == token_hash(body.token), EmailToken.kind == "verify")
        .with_for_update()
        .one_or_none()
    )
    now = utcnow()
    if token is None or token.used_at is not None or token.expires_at <= now:
        raise ApiError(400, "invalid_token", "This verification link is invalid or expired.")
    token.used_at = now
    user = db.get(User, token.user_id)
    user.email_verified = True
    db.commit()
    return {"verified": True}


@router.post("/resend-verification", status_code=202)
def resend_verification(body: EmailBody, request: Request, db: Session = Depends(get_db)):
    settings = request.app.state.settings
    email = normalize_email(body.email)
    user = db.query(User).filter(User.email == email).one_or_none()
    if user and not user.email_verified:
        last = (
            db.query(EmailToken)
            .filter(EmailToken.user_id == user.id, EmailToken.kind == "verify")
            .order_by(EmailToken.created_at.desc())
            .first()
        )
        if last and (utcnow() - last.created_at).total_seconds() < 60:
            raise ApiError(
                429,
                "resend_too_soon",
                "Wait before requesting another email.",
                {"retry_after_seconds": 60},
                {"Retry-After": "60"},
            )
        send_email_token(db, request, user, "verify", settings)
        db.commit()
    return {"status": "accepted"}


@router.post("/signin")
def signin(body: SigninBody, request: Request, db: Session = Depends(get_db)):
    settings = request.app.state.settings
    user = db.query(User).filter(User.email == normalize_email(body.email)).one_or_none()
    password_hash = user.password_hash if user is not None else _DUMMY_HASH
    if user is None or not verify_password(body.password, password_hash):
        raise ApiError(401, "invalid_credentials", "The email or password is incorrect.")
    if not user.email_verified:
        raise ApiError(403, "email_not_verified", "Verify your email before signing in.")
    sess = AuthSession(
        user_id=user.id,
        access_hash="pending",
        refresh_hash="pending",
        access_expires_at=utcnow(),
        refresh_expires_at=utcnow(),
    )
    db.add(sess)
    db.flush()
    sess.family_id = sess.id
    tokens = issue_tokens(db, settings, sess)
    db.commit()
    return tokens


@router.post("/refresh")
def refresh(body: RefreshBody, request: Request, db: Session = Depends(get_db)):
    settings = request.app.state.settings
    # Row lock: a concurrent refresh with the same token waits here. After the
    # first rotation commits, the WHERE clause no longer matches the old hash,
    # so the second call falls into the reuse branch and revokes the family.
    sess = (
        db.query(AuthSession)
        .filter(AuthSession.refresh_hash == token_hash(body.refresh_token))
        .with_for_update()
        .one_or_none()
    )
    if sess is None:
        used = (
            db.query(UsedRefreshToken)
            .filter(UsedRefreshToken.token_hash == token_hash(body.refresh_token))
            .one_or_none()
        )
        if used is not None:
            # Reuse of a rotated refresh token: revoke the whole session family.
            revoke_all_sessions(db, used.user_id)
            db.commit()
        raise ApiError(401, "invalid_refresh", "Sign in again.")
    if sess.revoked_at is not None:
        revoke_all_sessions(db, sess.user_id)
        db.commit()
        raise ApiError(401, "invalid_refresh", "Sign in again.")
    if sess.refresh_expires_at <= utcnow():
        sess.revoked_at = utcnow()
        db.commit()
        raise ApiError(401, "invalid_refresh", "Sign in again.")
    old_hash = sess.refresh_hash
    tokens = issue_tokens(db, settings, sess)
    db.add(UsedRefreshToken(token_hash=old_hash, user_id=sess.user_id))
    db.commit()
    return tokens


@router.post("/signout", status_code=204)
def signout(
    request: Request,
    auth: tuple = Depends(current_session),
    db: Session = Depends(get_db),
):
    _, sess = auth
    sess.revoked_at = utcnow()
    db.commit()
    return Response(status_code=204)


@router.post("/password-reset/request", status_code=202)
def password_reset_request(body: EmailBody, request: Request, db: Session = Depends(get_db)):
    settings = request.app.state.settings
    user = db.query(User).filter(User.email == normalize_email(body.email)).one_or_none()
    if user:
        send_email_token(db, request, user, "reset", settings)
        db.commit()
    # Generic response: does not reveal whether the account exists.
    return {"status": "accepted"}


@router.post("/password-reset/confirm")
def password_reset_confirm(body: ResetConfirmBody, db: Session = Depends(get_db)):
    token = (
        db.query(EmailToken)
        .filter(EmailToken.token_hash == token_hash(body.token), EmailToken.kind == "reset")
        .with_for_update()
        .one_or_none()
    )
    now = utcnow()
    if token is None or token.used_at is not None or token.expires_at <= now:
        raise ApiError(400, "invalid_token", "This reset link is invalid or expired.")
    problem = password_problem(body.new_password)
    if problem:
        raise ApiError(422, "weak_password", "The password is too weak.", {"reason": problem})
    user = db.get(User, token.user_id)
    token.used_at = now
    user.password_hash = hash_password(body.new_password)
    revoke_all_sessions(db, user.id)
    db.commit()
    return {"reset": True}
