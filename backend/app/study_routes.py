"""Study workspace endpoints (contract section 8)."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .deps import ApiError, current_user, get_db
from .models import (
    Document,
    Job,
    Note,
    PracticeQuestion,
    StudyBrief,
    StudySession,
    StudySet,
    StudySource,
    User,
)
from .security import utcnow

router = APIRouter(prefix="/v1", tags=["study"])


def parse_dt(value: str) -> datetime:
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        raise ApiError(422, "invalid_date", "Use an ISO-8601 date.")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


class StudySetCreate(BaseModel):
    title: str
    subject: str | None = None
    exam_at: str | None = None


class StudySetUpdate(BaseModel):
    title: str | None = None
    subject: str | None = None
    exam_at: str | None = None


class SourceBody(BaseModel):
    kind: str
    ref_id: str


class GenerateBody(BaseModel):
    confirm_regenerate: bool = False


class AssessmentBody(BaseModel):
    assessment: str


class SessionCreate(BaseModel):
    date: str
    topic: str
    duration_minutes: int = 45


class SessionUpdate(BaseModel):
    date: str | None = None
    topic: str | None = None
    duration_minutes: int | None = None
    done: bool | None = None


def owned_set(db: Session, user_id: str, set_id: str) -> StudySet:
    s = db.get(StudySet, set_id)
    if s is None or s.user_id != user_id:
        raise ApiError(404, "not_found", "Not found.")
    return s


def source_out(db: Session, src: StudySource) -> dict:
    if src.kind == "document":
        item = db.get(Document, src.ref_id)
        available = item is not None and item.status == "ready"
        label = item.filename if item is not None else "Source no longer available"
    else:
        item = db.get(Note, src.ref_id)
        available = item is not None
        label = (item.title or "Untitled note") if item is not None else "Source no longer available"
    return {"id": src.id, "kind": src.kind, "ref_id": src.ref_id, "label": label, "available": available}


def progress_of(db: Session, set_id: str) -> dict:
    sessions = db.query(StudySession).filter(StudySession.study_set_id == set_id).all()
    total = len(sessions)
    completed = sum(1 for s in sessions if s.done)
    return {
        "completed": completed,
        "total": total,
        "ratio": None if total == 0 else round(completed / total, 4),
    }


def set_out(db: Session, s: StudySet, detail: bool = False) -> dict:
    out = {
        "id": s.id,
        "title": s.title,
        "subject": s.subject,
        "exam_at": s.exam_at.isoformat() if s.exam_at else None,
        "created_at": s.created_at.isoformat(),
        "updated_at": s.updated_at.isoformat(),
        "progress": progress_of(db, s.id),
    }
    if detail:
        sources = db.query(StudySource).filter(StudySource.study_set_id == s.id).all()
        out["sources"] = [source_out(db, x) for x in sources]
        brief = (
            db.query(StudyBrief)
            .filter(StudyBrief.study_set_id == s.id)
            .order_by(StudyBrief.created_at.desc())
            .first()
        )
        out["brief"] = brief.content if brief else None
        practice = db.query(PracticeQuestion).filter(PracticeQuestion.study_set_id == s.id).all()
        out["practice"] = [
            {
                "id": p.id,
                "question": p.question,
                "answer": p.answer,
                "explanation": p.explanation,
                "assessment": p.assessment,
            }
            for p in practice
        ]
        sessions = (
            db.query(StudySession)
            .filter(StudySession.study_set_id == s.id)
            .order_by(StudySession.date.asc())
            .all()
        )
        out["sessions"] = [
            {
                "id": x.id,
                "date": x.date.isoformat(),
                "topic": x.topic,
                "duration_minutes": x.duration_minutes,
                "done": x.done,
            }
            for x in sessions
        ]
    return out


def available_source_text(db: Session, user_id: str, set_id: str) -> str:
    chunks = []
    for src in db.query(StudySource).filter(StudySource.study_set_id == set_id).all():
        if src.kind == "document":
            doc = db.get(Document, src.ref_id)
            if doc and doc.user_id == user_id and doc.status == "ready" and doc.text:
                chunks.append(f"[Document: {doc.filename}]\n{doc.text}")
        else:
            note = db.get(Note, src.ref_id)
            if note and note.user_id == user_id:
                chunks.append(f"[Note: {note.title}]\n{note.body}")
    return "\n\n".join(chunks)


@router.post("/study-sets", status_code=201)
def create_set(body: StudySetCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    exam_at = parse_dt(body.exam_at) if body.exam_at else None
    if exam_at is not None and exam_at <= utcnow():
        raise ApiError(422, "exam_date_not_future", "The exam date must be in the future.")
    s = StudySet(user_id=user.id, title=body.title[:200], subject=body.subject, exam_at=exam_at)
    db.add(s)
    db.commit()
    return set_out(db, s)


@router.get("/study-sets")
def list_sets(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(StudySet).filter(StudySet.user_id == user.id).order_by(StudySet.updated_at.desc()).all()
    return {"items": [set_out(db, s) for s in rows]}


@router.get("/study-sets/{set_id}")
def get_set(set_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return set_out(db, owned_set(db, user.id, set_id), detail=True)


@router.patch("/study-sets/{set_id}")
def update_set(
    set_id: str, body: StudySetUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    s = owned_set(db, user.id, set_id)
    if body.title is not None:
        s.title = body.title[:200]
    if body.subject is not None:
        s.subject = body.subject
    if body.exam_at is not None:
        exam_at = parse_dt(body.exam_at)
        if exam_at <= utcnow():
            raise ApiError(422, "exam_date_not_future", "The exam date must be in the future.")
        s.exam_at = exam_at
    s.updated_at = utcnow()
    db.commit()
    return set_out(db, s, detail=True)


@router.delete("/study-sets/{set_id}", status_code=204)
def delete_set(set_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = owned_set(db, user.id, set_id)
    db.delete(s)
    db.commit()
    return Response(status_code=204)


@router.post("/study-sets/{set_id}/sources", status_code=201)
def add_source(
    set_id: str, body: SourceBody, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    s = owned_set(db, user.id, set_id)
    if body.kind == "document":
        doc = db.get(Document, body.ref_id)
        if doc is None or doc.user_id != user.id:
            raise ApiError(404, "not_found", "Not found.")
        if doc.status != "ready":
            raise ApiError(409, "document_not_ready", "The document is not ready yet.")
    elif body.kind == "note":
        note = db.get(Note, body.ref_id)
        if note is None or note.user_id != user.id:
            raise ApiError(404, "not_found", "Not found.")
    else:
        raise ApiError(422, "invalid_source_kind", "Source kind must be document or note.")
    exists = (
        db.query(StudySource)
        .filter(
            StudySource.study_set_id == set_id,
            StudySource.kind == body.kind,
            StudySource.ref_id == body.ref_id,
        )
        .one_or_none()
    )
    if exists:
        raise ApiError(409, "duplicate_source", "This source is already attached.")
    src = StudySource(study_set_id=set_id, kind=body.kind, ref_id=body.ref_id)
    s.updated_at = utcnow()
    db.add(src)
    db.commit()
    return source_out(db, src)


@router.delete("/study-sets/{set_id}/sources/{source_id}", status_code=204)
def remove_source(
    set_id: str, source_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    owned_set(db, user.id, set_id)
    src = db.get(StudySource, source_id)
    if src is None or src.study_set_id != set_id:
        raise ApiError(404, "not_found", "Not found.")
    db.delete(src)
    db.commit()
    return Response(status_code=204)


def queue_generation(db: Session, user_id: str, set_id: str, kind: str) -> dict:
    job = Job(user_id=user_id, kind=kind, payload={"study_set_id": set_id}, status="queued")
    db.add(job)
    db.commit()
    return {"job_id": job.id, "status": "queued"}


@router.post("/study-sets/{set_id}/brief/generate", status_code=202)
def generate_brief(
    set_id: str,
    body: GenerateBody,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    owned_set(db, user.id, set_id)
    if not available_source_text(db, user.id, set_id).strip():
        raise ApiError(422, "not_enough_source_text", "Add at least one ready source first.")
    existing = db.query(StudyBrief).filter(StudyBrief.study_set_id == set_id).first()
    if existing and not body.confirm_regenerate:
        raise ApiError(409, "confirmation_required", "Confirm before replacing the existing brief.")
    return queue_generation(db, user.id, set_id, "study_brief")


@router.post("/study-sets/{set_id}/practice/generate", status_code=202)
def generate_practice(
    set_id: str,
    body: GenerateBody,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    owned_set(db, user.id, set_id)
    if not available_source_text(db, user.id, set_id).strip():
        raise ApiError(422, "not_enough_source_text", "Add at least one ready source first.")
    existing = db.query(PracticeQuestion).filter(PracticeQuestion.study_set_id == set_id).first()
    if existing and not body.confirm_regenerate:
        raise ApiError(409, "confirmation_required", "Confirm before replacing existing questions.")
    return queue_generation(db, user.id, set_id, "practice")


@router.patch("/practice/{practice_id}/assessment")
def assess_practice(
    practice_id: str,
    body: AssessmentBody,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    p = db.get(PracticeQuestion, practice_id)
    if p is None or owned_set(db, user.id, p.study_set_id).user_id != user.id:
        raise ApiError(404, "not_found", "Not found.")
    if body.assessment not in ("got_it", "review"):
        raise ApiError(422, "invalid_assessment", "Use got_it or review.")
    p.assessment = body.assessment
    db.commit()
    return {"id": p.id, "assessment": p.assessment}


@router.post("/study-sets/{set_id}/plan/generate", status_code=202)
def generate_plan(
    set_id: str,
    body: GenerateBody,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    s = owned_set(db, user.id, set_id)
    if s.exam_at is None:
        raise ApiError(422, "exam_date_required", "Add an exam date before generating a plan.")
    brief = db.query(StudyBrief).filter(StudyBrief.study_set_id == set_id).first()
    if brief is None and not available_source_text(db, user.id, set_id).strip():
        raise ApiError(422, "not_enough_source_text", "Add sources or a study brief first.")
    existing = db.query(StudySession).filter(StudySession.study_set_id == set_id).first()
    if existing and not body.confirm_regenerate:
        raise ApiError(409, "confirmation_required", "Confirm before replacing the existing plan.")
    return queue_generation(db, user.id, set_id, "study_plan")


@router.get("/study-sets/{set_id}/sessions")
def list_sessions(set_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    owned_set(db, user.id, set_id)
    rows = (
        db.query(StudySession)
        .filter(StudySession.study_set_id == set_id)
        .order_by(StudySession.date.asc())
        .all()
    )
    return {
        "items": [
            {
                "id": x.id,
                "date": x.date.isoformat(),
                "topic": x.topic,
                "duration_minutes": x.duration_minutes,
                "done": x.done,
            }
            for x in rows
        ]
    }


@router.post("/study-sets/{set_id}/sessions", status_code=201)
def create_session(
    set_id: str, body: SessionCreate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    s = owned_set(db, user.id, set_id)
    when = parse_dt(body.date)
    if s.exam_at is not None and when > s.exam_at:
        raise ApiError(422, "invalid_date", "Sessions must be on or before the exam date.")
    if body.duration_minutes < 5 or body.duration_minutes > 600:
        raise ApiError(422, "invalid_duration", "Duration must be between 5 and 600 minutes.")
    x = StudySession(
        study_set_id=set_id,
        date=when,
        topic=body.topic[:200],
        duration_minutes=body.duration_minutes,
    )
    s.updated_at = utcnow()
    db.add(x)
    db.commit()
    return {
        "id": x.id,
        "date": x.date.isoformat(),
        "topic": x.topic,
        "duration_minutes": x.duration_minutes,
        "done": x.done,
    }


@router.patch("/study-sets/{set_id}/sessions/{session_id}")
def update_session(
    set_id: str,
    session_id: str,
    body: SessionUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    s = owned_set(db, user.id, set_id)
    x = db.get(StudySession, session_id)
    if x is None or x.study_set_id != set_id:
        raise ApiError(404, "not_found", "Not found.")
    if body.date is not None:
        when = parse_dt(body.date)
        if s.exam_at is not None and when > s.exam_at:
            raise ApiError(422, "invalid_date", "Sessions must be on or before the exam date.")
        x.date = when
    if body.topic is not None:
        x.topic = body.topic[:200]
    if body.duration_minutes is not None:
        if body.duration_minutes < 5 or body.duration_minutes > 600:
            raise ApiError(422, "invalid_duration", "Duration must be between 5 and 600 minutes.")
        x.duration_minutes = body.duration_minutes
    if body.done is not None:
        x.done = body.done
    s.updated_at = utcnow()
    db.commit()
    return {
        "id": x.id,
        "date": x.date.isoformat(),
        "topic": x.topic,
        "duration_minutes": x.duration_minutes,
        "done": x.done,
    }


@router.delete("/study-sets/{set_id}/sessions/{session_id}", status_code=204)
def delete_session(
    set_id: str, session_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    owned_set(db, user.id, set_id)
    x = db.get(StudySession, session_id)
    if x is None or x.study_set_id != set_id:
        raise ApiError(404, "not_found", "Not found.")
    db.delete(x)
    db.commit()
    return Response(status_code=204)


@router.get("/study/workspace")
def workspace(user: User = Depends(current_user), db: Session = Depends(get_db)):
    now = utcnow()
    rows = db.query(StudySet).filter(StudySet.user_id == user.id).order_by(StudySet.updated_at.desc()).all()
    items = []
    for s in rows:
        countdown = None
        if s.exam_at is not None:
            countdown = max(0, (s.exam_at - now).days)
        items.append(
            {
                "id": s.id,
                "title": s.title,
                "subject": s.subject,
                "exam_at": s.exam_at.isoformat() if s.exam_at else None,
                "exam_countdown_days": countdown,
                "progress": progress_of(db, s.id),
                "last_activity": s.updated_at.isoformat(),
            }
        )
    return {"items": items}
