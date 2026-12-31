"""Account, plan, usage, and export endpoints (API contract sections 4, 5, 11)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .auth_routes import send_email_token
from .deps import (
    ApiError,
    current_user,
    get_db,
    normalize_email,
    revoke_all_sessions,
    valid_email,
)
from .models import Document, Job, User
from .security import utcnow, verify_password
from .usage import month_period, usage_totals

router = APIRouter(prefix="/v1", tags=["account"])


class PreferencesBody(BaseModel):
    locale: str | None = None
    theme: str | None = None
    provider_notice_acknowledged: bool | None = None


class CorrectEmailBody(BaseModel):
    password: str
    new_email: str


class DeleteAccountBody(BaseModel):
    password: str
    confirm: str


def prefs(user: User) -> dict:
    return {
        "locale": user.locale,
        "theme": user.theme,
        "provider_notice_acknowledged": user.provider_notice_acked_at is not None,
        "provider_notice_acknowledged_at": user.provider_notice_acked_at.isoformat()
        if user.provider_notice_acked_at
        else None,
    }


@router.get("/account/me")
def account_me(user: User = Depends(current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "email_verified": user.email_verified,
        "plan": "free",
        "locale": user.locale,
        "created_at": user.created_at.isoformat(),
    }


@router.get("/account/preferences")
def get_preferences(user: User = Depends(current_user)):
    return prefs(user)


@router.patch("/account/preferences")
def patch_preferences(
    body: PreferencesBody, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    if body.locale is not None:
        if body.locale not in ("id", "en"):
            raise ApiError(422, "invalid_locale", "Locale must be id or en.")
        user.locale = body.locale
    if body.theme is not None:
        if body.theme not in ("system", "light", "dark"):
            raise ApiError(422, "invalid_theme", "Unknown theme.")
        user.theme = body.theme
    if body.provider_notice_acknowledged is True and user.provider_notice_acked_at is None:
        user.provider_notice_acked_at = utcnow()
    db.commit()
    return prefs(user)


@router.post("/account/correct-email")
def correct_email(
    body: CorrectEmailBody,
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    settings = request.app.state.settings
    if not verify_password(body.password, user.password_hash):
        raise ApiError(401, "reauthentication_required", "Re-enter your password.")
    email = normalize_email(body.new_email)
    if not valid_email(email):
        raise ApiError(422, "invalid_email", "Enter a valid email address.")
    other = db.query(User).filter(User.email == email, User.id != user.id).one_or_none()
    if other:
        raise ApiError(409, "email_in_use", "This email cannot be used.")
    user.email = email
    user.email_verified = False
    revoke_all_sessions(db, user.id)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "email_in_use", "This email cannot be used.")
    send_email_token(db, request, user, "verify", settings)
    db.commit()
    return {"verification_required": True, "email": email}


@router.post("/account/delete")
def delete_account(
    body: DeleteAccountBody,
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(body.password, user.password_hash):
        raise ApiError(401, "reauthentication_required", "Re-enter your password.")
    if body.confirm != "DELETE":
        raise ApiError(422, "confirmation_required", "Type DELETE to confirm account deletion.")
    store = request.app.state.store
    for doc in db.query(Document).filter(Document.user_id == user.id).all():
        store.delete(doc.object_key)
    revoke_all_sessions(db, user.id)
    db.delete(user)
    db.commit()
    return {"deleted": True}


@router.get("/plan")
def plan(request: Request, user: User = Depends(current_user)):
    settings = request.app.state.settings
    return {
        "plan": "free",
        "name": "Free (closed beta)",
        "purchases_enabled": False,
        "entitlements": {
            "requests_per_month": settings.free_requests_per_month,
            "tokens_per_month": settings.free_tokens_per_month,
        },
    }


@router.get("/usage")
def usage(
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    settings = request.app.state.settings
    totals = usage_totals(db, user.id)
    start, end = month_period()
    remaining_requests = max(0, settings.free_requests_per_month - totals["requests_used"])
    used_tokens = totals["input_tokens"] + totals["output_tokens"]
    remaining_tokens = max(0, settings.free_tokens_per_month - used_tokens)
    return {
        "plan": "free",
        "period_start": start.isoformat(),
        "reset_at": end.isoformat(),
        "requests_used": totals["requests_used"],
        "input_tokens": totals["input_tokens"],
        "output_tokens": totals["output_tokens"],
        "requests_limit": settings.free_requests_per_month,
        "tokens_limit": settings.free_tokens_per_month,
        "remaining_requests": remaining_requests,
        "remaining_tokens": remaining_tokens,
    }


@router.post("/account/export/request", status_code=202)
def request_export(user: User = Depends(current_user), db: Session = Depends(get_db)):
    job = Job(user_id=user.id, kind="export", payload={}, status="queued")
    db.add(job)
    db.commit()
    return {"job_id": job.id, "status": "queued"}


def _export_job(db: Session, user: User, job_id: str) -> Job:
    job = db.get(Job, job_id)
    if job is None or job.user_id != user.id or job.kind != "export":
        raise ApiError(404, "not_found", "Not found.")
    return job


@router.get("/account/export/{job_id}")
def export_status(job_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    job = _export_job(db, user, job_id)
    return {
        "job_id": job.id,
        "status": job.status,
        "error": job.error,
        "download_url": f"/v1/account/export/{job.id}/download" if job.status == "succeeded" else None,
    }


@router.get("/account/export/{job_id}/download")
def export_download(job_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    job = _export_job(db, user, job_id)
    if job.status != "succeeded" or job.result is None:
        raise ApiError(409, "export_not_ready", "The export is not ready.")
    return JSONResponse(
        content=job.result,
        headers={"Content-Disposition": f'attachment; filename="axiomies-export-{job.id}.json"'},
    )
