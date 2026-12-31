"""Background job queue, worker, and job status endpoint (contract section 12)."""
from __future__ import annotations

import base64
import io
import json
from datetime import timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends
from pypdf import PdfReader
from sqlalchemy import select
from sqlalchemy.orm import Session

from .deps import ApiError, current_user, get_db
from .gateway import GatewayRequest, ProviderError, estimate_tokens, system_prompt
from .models import (
    Conversation,
    Document,
    Job,
    Message,
    Note,
    PracticeQuestion,
    StudyBrief,
    StudySession,
    StudySet,
    StudySource,
    UsageEvent,
    User,
)
from .security import utcnow
from .usage import mark_usage_unknown, reserve_usage, settle_usage

router = APIRouter(prefix="/v1", tags=["jobs"])


def extract_text(content_type: str, data: bytes) -> str:
    if content_type == "application/pdf":
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    return data.decode("utf-8").strip()


def job_out(job: Job) -> dict:
    out: dict[str, Any] = {
        "id": job.id,
        "kind": job.kind,
        "status": job.status,
        "error": job.error,
        "created_at": job.created_at.isoformat(),
        "updated_at": job.updated_at.isoformat(),
    }
    if job.status == "succeeded" and job.kind != "export":
        out["result"] = job.result
    return out


@router.get("/jobs/{job_id}")
def get_job(job_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if job is None or job.user_id != user.id:
        raise ApiError(404, "not_found", "Not found.")
    return job_out(job)


def _source_text(db: Session, user_id: str, set_id: str) -> tuple[str, list[str]]:
    chunks: list[str] = []
    labels: list[str] = []
    for src in db.query(StudySource).filter(StudySource.study_set_id == set_id).all():
        if src.kind == "document":
            doc = db.get(Document, src.ref_id)
            if doc and doc.user_id == user_id and doc.status == "ready" and doc.text:
                chunks.append(f"[Document: {doc.filename}]\n{doc.text}")
                labels.append(f"document:{doc.filename}")
        else:
            note = db.get(Note, src.ref_id)
            if note and note.user_id == user_id:
                chunks.append(f"[Note: {note.title}]\n{note.body}")
                labels.append(f"note:{note.title or 'Untitled note'}")
    return "\n\n".join(chunks), labels


def _parse_json(text: str) -> Any:
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        return None


def _model_for(settings) -> dict:
    models = settings.allowed_models or []
    if not models:
        raise ProviderError("provider_not_configured", "no model configured")
    return models[0]


def _complete_with_usage(db: Session, settings, gateway, user_id: str, kind: str, model: dict, prompt: str) -> str:
    input_tokens = estimate_tokens(prompt) + 40
    event = reserve_usage(db, user_id, kind, settings, model, input_tokens, 512)
    event_id = event.id
    # Commit the reservation before the provider call so the lock rows are not
    # held during network I/O, and so a crash during the call leaves a durable
    # ``reserved`` row that later expires to ``unknown`` (fail closed).
    db.commit()
    req = GatewayRequest(
        model_key=model["key"],
        provider=model["provider"],
        model=model["model"],
        messages=[{"role": "system", "content": system_prompt("id")}, {"role": "user", "content": prompt}],
        locale="id",
    )
    try:
        result = gateway.complete(req)
    except ProviderError:
        # The provider may have billed the call even when it failed.
        mark_usage_unknown(db, db.get(UsageEvent, event_id))
        db.commit()
        raise
    except Exception:
        db.rollback()
        mark_usage_unknown(db, db.get(UsageEvent, event_id))
        db.commit()
        raise ProviderError("provider_error", "provider call failed")
    settle_usage(db, db.get(UsageEvent, event_id), model, result.input_tokens, result.output_tokens)
    return result.text


def _generate_brief(db: Session, job: Job, settings, gateway) -> dict:
    set_id = job.payload["study_set_id"]
    s = db.get(StudySet, set_id)
    if s is None:
        raise ProviderError("source_unavailable", "study set missing")
    source_text, labels = _source_text(db, job.user_id, set_id)
    if not source_text.strip():
        raise ProviderError("not_enough_source_text", "no source text")
    model = _model_for(settings)
    prompt = (
        "Summarize key concepts from these selected study sources as JSON "
        '{"key_concepts":[{"concept":"...","explanation":"...","sources":["..."]}]}.\n\n'
        + source_text
    )
    text = _complete_with_usage(db, settings, gateway, job.user_id, "study_brief", model, prompt)
    parsed = _parse_json(text)
    if isinstance(parsed, dict) and parsed.get("key_concepts"):
        content = parsed
    else:
        content = {
            "key_concepts": [
                {
                    "concept": "Study focus",
                    "explanation": text,
                    "sources": labels,
                }
            ]
        }
    content["ai_generated"] = True
    content["label"] = "AI-generated"
    content["sources"] = labels
    for old in db.query(StudyBrief).filter(StudyBrief.study_set_id == set_id).all():
        db.delete(old)
    db.add(StudyBrief(study_set_id=set_id, content=content))
    s.updated_at = utcnow()
    return {"study_set_id": set_id, "brief": True}


def _generate_practice(db: Session, job: Job, settings, gateway) -> dict:
    set_id = job.payload["study_set_id"]
    s = db.get(StudySet, set_id)
    if s is None:
        raise ProviderError("source_unavailable", "study set missing")
    source_text, labels = _source_text(db, job.user_id, set_id)
    if not source_text.strip():
        raise ProviderError("not_enough_source_text", "no source text")
    model = _model_for(settings)
    prompt = (
        "Write practice questions from these sources as JSON "
        '{"questions":[{"question":"...","answer":"...","explanation":"..."}]}.\n\n'
        + source_text
    )
    text = _complete_with_usage(db, settings, gateway, job.user_id, "practice", model, prompt)
    parsed = _parse_json(text)
    items: list[dict] = []
    if isinstance(parsed, dict) and isinstance(parsed.get("questions"), list):
        items = parsed["questions"]
    elif isinstance(parsed, list):
        items = parsed
    if not items:
        items = [{"question": "Explain the main idea from your sources.", "answer": text, "explanation": "Generated from your selected sources."}]
    for old in db.query(PracticeQuestion).filter(PracticeQuestion.study_set_id == set_id).all():
        db.delete(old)
    for item in items:
        if not isinstance(item, dict):
            continue
        db.add(
            PracticeQuestion(
                study_set_id=set_id,
                question=str(item.get("question", ""))[:2000],
                answer=str(item.get("answer", ""))[:4000],
                explanation=str(item.get("explanation", ""))[:4000],
            )
        )
    s.updated_at = utcnow()
    return {"study_set_id": set_id, "questions": len(items)}


def _generate_plan(db: Session, job: Job, settings, gateway) -> dict:
    set_id = job.payload["study_set_id"]
    s = db.get(StudySet, set_id)
    if s is None:
        raise ProviderError("source_unavailable", "study set missing")
    if s.exam_at is None or s.exam_at <= utcnow():
        raise ProviderError("exam_date_passed", "exam date missing or passed")
    source_text, labels = _source_text(db, job.user_id, set_id)
    brief = (
        db.query(StudyBrief)
        .filter(StudyBrief.study_set_id == set_id)
        .order_by(StudyBrief.created_at.desc())
        .first()
    )
    model = _model_for(settings)
    topics = ["Review your sources"]
    if brief is not None:
        concepts = brief.content.get("key_concepts") if isinstance(brief.content, dict) else None
        if isinstance(concepts, list) and concepts:
            topics = [str(c.get("concept", "Review"))[:120] for c in concepts if isinstance(c, dict)]
    prompt = (
        "Build a short study plan before the exam as JSON "
        '{"sessions":[{"date":"ISO-8601","topic":"...","duration_minutes":45}]}.\n'
        f"Exam date: {s.exam_at.isoformat()}\nSources: {source_text[:4000]}\n"
    )
    text = _complete_with_usage(db, settings, gateway, job.user_id, "study_plan", model, prompt)
    parsed = _parse_json(text)
    sessions: list[dict] = []
    if isinstance(parsed, dict) and isinstance(parsed.get("sessions"), list):
        sessions = parsed["sessions"]
    now = utcnow()
    existing = db.query(StudySession).filter(StudySession.study_set_id == set_id).all()
    if not sessions:
        span = s.exam_at - now
        count = 3 if span >= timedelta(days=3) else (2 if span >= timedelta(days=1) else 1)
        sessions = []
        for i in range(count):
            when = now + span * (i + 1) / (count + 1)
            if when > s.exam_at:
                when = s.exam_at - timedelta(minutes=30)
            sessions.append(
                {
                    "date": when.isoformat(),
                    "topic": topics[i % len(topics)],
                    "duration_minutes": 45,
                }
            )
    for old in existing:
        db.delete(old)
    added = 0
    for item in sessions:
        if not isinstance(item, dict):
            continue
        try:
            from datetime import datetime

            when = datetime.fromisoformat(str(item.get("date")).replace("Z", "+00:00"))
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
        except (ValueError, TypeError):
            continue
        if when > s.exam_at:
            when = s.exam_at - timedelta(minutes=30)
        dur = item.get("duration_minutes", 45)
        if not isinstance(dur, int) or dur < 5 or dur > 600:
            dur = 45
        db.add(
            StudySession(
                study_set_id=set_id,
                date=when,
                topic=str(item.get("topic", "Study session"))[:200],
                duration_minutes=dur,
            )
        )
        added += 1
    s.updated_at = utcnow()
    return {"study_set_id": set_id, "sessions": added}


def _process_document(db: Session, job: Job, store) -> dict:
    doc_id = job.payload["document_id"]
    doc = db.get(Document, doc_id)
    if doc is None:
        raise ProviderError("source_unavailable", "document missing")
    try:
        text = extract_text(doc.content_type, store.get(doc.object_key))
    except Exception:
        doc.status = "failed"
        doc.error = "extraction_failed"
        return {"document_id": doc_id, "status": "failed"}
    if not text.strip():
        doc.status = "failed"
        doc.error = "no_text_layer"
        return {"document_id": doc_id, "status": "failed"}
    doc.text = text
    doc.status = "ready"
    doc.error = None
    return {"document_id": doc_id, "status": "ready"}


def _export(db: Session, job: Job, store) -> dict:
    user = db.get(User, job.user_id)
    if user is None:
        raise ProviderError("source_unavailable", "user missing")
    convs = db.query(Conversation).filter(Conversation.user_id == user.id).all()
    out_convs = []
    for c in convs:
        msgs = (
            db.query(Message)
            .filter(Message.conversation_id == c.id)
            .order_by(Message.created_at.asc())
            .all()
        )
        out_convs.append(
            {
                "id": c.id,
                "title": c.title,
                "model_key": c.model_key,
                "created_at": c.created_at.isoformat(),
                "messages": [
                    {"role": m.role, "content": m.content, "status": m.status, "created_at": m.created_at.isoformat()}
                    for m in msgs
                ],
            }
        )
    notes = db.query(Note).filter(Note.user_id == user.id).all()
    sets = db.query(StudySet).filter(StudySet.user_id == user.id).all()
    out_sets = []
    for s in sets:
        sources = db.query(StudySource).filter(StudySource.study_set_id == s.id).all()
        brief = (
            db.query(StudyBrief)
            .filter(StudyBrief.study_set_id == s.id)
            .order_by(StudyBrief.created_at.desc())
            .first()
        )
        practice = db.query(PracticeQuestion).filter(PracticeQuestion.study_set_id == s.id).all()
        sessions = db.query(StudySession).filter(StudySession.study_set_id == s.id).all()
        out_sets.append(
            {
                "id": s.id,
                "title": s.title,
                "subject": s.subject,
                "exam_at": s.exam_at.isoformat() if s.exam_at else None,
                "sources": [{"kind": x.kind, "ref_id": x.ref_id} for x in sources],
                "brief": brief.content if brief else None,
                "practice": [
                    {"question": p.question, "answer": p.answer, "explanation": p.explanation, "assessment": p.assessment}
                    for p in practice
                ],
                "sessions": [
                    {"date": x.date.isoformat(), "topic": x.topic, "duration_minutes": x.duration_minutes, "done": x.done}
                    for x in sessions
                ],
            }
        )
    docs = db.query(Document).filter(Document.user_id == user.id).all()
    out_docs = []
    for d in docs:
        item = {
            "id": d.id,
            "filename": d.filename,
            "content_type": d.content_type,
            "size_bytes": d.size_bytes,
            "status": d.status,
            "text": d.text,
        }
        try:
            item["file_base64"] = base64.b64encode(store.get(d.object_key)).decode("ascii")
        except FileNotFoundError:
            item["file_base64"] = None
        out_docs.append(item)
    usage = db.query(UsageEvent).filter(UsageEvent.user_id == user.id).order_by(UsageEvent.created_at.asc()).all()
    return {
        "exported_at": utcnow().isoformat(),
        "user": {"id": user.id, "email": user.email, "locale": user.locale, "created_at": user.created_at.isoformat()},
        "conversations": out_convs,
        "notes": [{"id": n.id, "title": n.title, "body": n.body, "study_set_id": n.study_set_id} for n in notes],
        "study_sets": out_sets,
        "documents": out_docs,
        "usage": [
            {
                "kind": u.kind,
                "status": u.status,
                "input_tokens": u.input_tokens,
                "output_tokens": u.output_tokens,
                "cost_usd": u.cost_usd,
                "created_at": u.created_at.isoformat(),
            }
            for u in usage
        ],
    }


def requeue_stale_jobs(db: Session, settings, now=None) -> int:
    """Recover jobs left in ``processing`` by a dead worker.

    A job whose lease expired is put back in the queue until max attempts is
    reached, then marked failed. A worker that is still alive but slow can
    still be duplicated if it exceeds the lease; keep the lease longer than
    the slowest expected job.
    """
    now = now or utcnow()
    cutoff = now - timedelta(seconds=settings.job_lease_seconds)
    rows = (
        db.execute(
            select(Job)
            .where(Job.status == "processing", Job.locked_at.is_not(None), Job.locked_at < cutoff)
            .with_for_update(skip_locked=True)
        )
        .scalars()
        .all()
    )
    for job in rows:
        if job.attempts >= settings.max_job_attempts:
            job.status = "failed"
            job.error = "worker_lease_expired"
            job.locked_at = None
        else:
            job.status = "queued"
            job.locked_at = None
        job.updated_at = now
    if rows:
        db.commit()
    return len(rows)


def run_next_job(app) -> bool:
    """Claim one queued job with FOR UPDATE SKIP LOCKED and process it."""
    settings = app.state.settings
    gateway = app.state.gateway
    store = app.state.store
    db: Session = app.state.session_factory()
    try:
        requeue_stale_jobs(db, settings)
        job = db.execute(
            select(Job)
            .where(Job.status == "queued")
            .order_by(Job.created_at.asc())
            .limit(1)
            .with_for_update(skip_locked=True)
        ).scalar_one_or_none()
        if job is None:
            return False
        job.status = "processing"
        job.attempts += 1
        job.locked_at = utcnow()
        job.updated_at = utcnow()
        db.commit()
        job_id = job.id
        try:
            if job.kind == "document_process":
                result = _process_document(db, job, store)
            elif job.kind == "export":
                result = _export(db, job, store)
            elif job.kind == "study_brief":
                result = _generate_brief(db, job, settings, gateway)
            elif job.kind == "practice":
                result = _generate_practice(db, job, settings, gateway)
            elif job.kind == "study_plan":
                result = _generate_plan(db, job, settings, gateway)
            else:
                raise ProviderError("unknown_job", "unknown job kind")
            job = db.get(Job, job_id)
            job.status = "succeeded"
            job.result = result
            job.error = None
            job.locked_at = None
            job.updated_at = utcnow()
            db.commit()
        except ApiError as exc:
            db.rollback()
            _fail_job(app, job_id, exc.code)
        except ProviderError as exc:
            db.rollback()
            _fail_job(app, job_id, exc.code)
        except Exception:
            db.rollback()
            _fail_job(app, job_id, "processing_failed")
    finally:
        db.close()
    return True


def _fail_job(app, job_id: str, code: str) -> None:
    db: Session = app.state.session_factory()
    try:
        job = db.get(Job, job_id)
        if job is not None:
            job.status = "failed"
            job.error = code
            job.locked_at = None
            job.updated_at = utcnow()
            db.commit()
    finally:
        db.close()


def run_all_jobs(app, limit: int = 50) -> int:
    count = 0
    while count < limit and run_next_job(app):
        count += 1
    return count
