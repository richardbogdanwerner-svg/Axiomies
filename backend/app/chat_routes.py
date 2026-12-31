"""Conversations, models, and streaming chat (contract section 9)."""
from __future__ import annotations

import json
import time
import uuid

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .context_util import resolve_context
from .deps import ApiError, current_user, get_db, require_verified
from .gateway import ProviderError, build_request, estimate_tokens
from .models import (
    Conversation,
    Document,
    Message,
    MessageContext,
    Note,
    UsageEvent,
    User,
)
from .security import utcnow
from .usage import mark_usage_unknown, release_usage, reserve_usage, settle_usage

router = APIRouter(prefix="/v1", tags=["chat"])


class ConversationCreate(BaseModel):
    title: str | None = None
    model_key: str | None = None


class ConversationUpdate(BaseModel):
    title: str | None = None
    model_key: str | None = None


class MessageBody(BaseModel):
    content: str
    model_key: str | None = None
    context_document_ids: list[str] = []
    context_note_ids: list[str] = []
    request_id: str | None = None


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def owned_conversation(db: Session, user_id: str, conv_id: str) -> Conversation:
    conv = db.get(Conversation, conv_id)
    if conv is None or conv.user_id != user_id:
        raise ApiError(404, "not_found", "Not found.")
    return conv


def resolve_model(settings, model_key: str | None) -> dict:
    models = settings.allowed_models or []
    if not models:
        raise ApiError(422, "provider_not_configured", "No model is available.")
    if model_key is None:
        return models[0]
    for m in models:
        if m.get("key") == model_key:
            return m
    raise ApiError(422, "invalid_model", "This model is not available.")


def message_out(db: Session, m: Message) -> dict:
    ctx = []
    for link in db.query(MessageContext).filter(MessageContext.message_id == m.id).all():
        if link.kind == "document":
            item = db.get(Document, link.ref_id)
            available = item is not None and item.status == "ready"
        else:
            item = db.get(Note, link.ref_id)
            available = item is not None
        ctx.append(
            {
                "kind": link.kind,
                "ref_id": link.ref_id,
                "label": link.label if available else "Source no longer available",
                "available": available,
            }
        )
    return {
        "id": m.id,
        "role": m.role,
        "content": m.content,
        "status": m.status,
        "model_key": m.model_key,
        "created_at": m.created_at.isoformat(),
        "context": ctx,
    }


def _assistant_for_request(db: Session, user_msg: Message) -> Message | None:
    return (
        db.query(Message)
        .filter(
            Message.conversation_id == user_msg.conversation_id,
            Message.role == "assistant",
            Message.created_at >= user_msg.created_at,
        )
        .order_by(Message.created_at.asc())
        .first()
    )


def _replay_or_in_progress(db: Session, conv_id: str, existing: Message) -> StreamingResponse:
    assistant = _assistant_for_request(db, existing)
    if assistant is None:
        raise ApiError(409, "request_in_progress", "This request is still being processed.")

    def replay():
        yield sse(
            "start",
            {"conversation_id": conv_id, "message_id": assistant.id, "model_key": assistant.model_key},
        )
        yield sse("delta", {"message_id": assistant.id, "text": assistant.content})
        yield sse("usage", {"input_tokens": assistant.input_tokens, "output_tokens": assistant.output_tokens})
        yield sse("complete", {"message_id": assistant.id, "status": assistant.status})

    return StreamingResponse(replay(), media_type="text/event-stream")


@router.get("/conversations")
def list_conversations(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Conversation)
        .filter(Conversation.user_id == user.id)
        .order_by(Conversation.updated_at.desc())
        .limit(100)
        .all()
    )
    items = []
    for conv in rows:
        last = (
            db.query(Message)
            .filter(Message.conversation_id == conv.id)
            .order_by(Message.created_at.desc())
            .first()
        )
        items.append(
            {
                "id": conv.id,
                "title": conv.title,
                "model_key": conv.model_key,
                "updated_at": conv.updated_at.isoformat(),
                "preview": (last.content[:80] if last else ""),
            }
        )
    return {"items": items}


@router.post("/conversations", status_code=201)
def create_conversation(
    body: ConversationCreate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    conv = Conversation(
        user_id=user.id,
        title=body.title[:200] if body.title else None,
        model_key=body.model_key,
    )
    db.add(conv)
    db.commit()
    return {"id": conv.id, "title": conv.title, "model_key": conv.model_key}


@router.get("/conversations/{conv_id}")
def get_conversation(conv_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    conv = owned_conversation(db, user.id, conv_id)
    msgs = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return {
        "id": conv.id,
        "title": conv.title,
        "model_key": conv.model_key,
        "created_at": conv.created_at.isoformat(),
        "updated_at": conv.updated_at.isoformat(),
        "messages": [message_out(db, m) for m in msgs],
    }


@router.patch("/conversations/{conv_id}")
def update_conversation(
    conv_id: str,
    body: ConversationUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    conv = owned_conversation(db, user.id, conv_id)
    if body.title is not None:
        conv.title = body.title[:200]
    if body.model_key is not None:
        conv.model_key = body.model_key
    conv.updated_at = utcnow()
    db.commit()
    return {"id": conv.id, "title": conv.title, "model_key": conv.model_key}


@router.delete("/conversations/{conv_id}", status_code=204)
def delete_conversation(conv_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    conv = owned_conversation(db, user.id, conv_id)
    db.delete(conv)
    db.commit()
    return Response(status_code=204)


@router.get("/models")
def models(request: Request, user: User = Depends(current_user)):
    settings = request.app.state.settings
    return {
        "items": [
            {
                "key": m["key"],
                "provider": m["provider"],
                "model": m["model"],
                "display_name": m.get("display_name", m["model"]),
                "speed_depth": m.get("speed_depth", "balanced"),
                "capabilities": m.get("capabilities", []),
            }
            for m in (settings.allowed_models or [])
        ]
    }


@router.post("/conversations/{conv_id}/messages")
def send_message(
    conv_id: str,
    body: MessageBody,
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    settings = request.app.state.settings
    app = request.app
    conv = owned_conversation(db, user.id, conv_id)
    require_verified(user)
    content = body.content.strip()
    if not content:
        raise ApiError(422, "empty_message", "Write a message first.")
    model = resolve_model(settings, body.model_key or conv.model_key)
    blocks = resolve_context(db, user.id, body.context_document_ids, body.context_note_ids)
    if blocks and user.provider_notice_acked_at is None:
        raise ApiError(
            409,
            "provider_notice_required",
            "Review and acknowledge the provider data-processing notice first.",
        )

    # Idempotent retry: same request_id replays the stored answer, no new usage.
    if body.request_id:
        existing = (
            db.query(Message)
            .filter(Message.user_id == user.id, Message.request_id == body.request_id)
            .one_or_none()
        )
        if existing is not None:
            return _replay_or_in_progress(db, conv.id, existing)

    history_rows = (
        db.query(Message)
        .filter(
            Message.conversation_id == conv.id,
            Message.status == "complete",
        )
        .order_by(Message.created_at.asc())
        .all()[-20:]
    )
    history = [{"role": m.role, "content": m.content} for m in history_rows]
    input_text = content + "".join(b["content"] for b in blocks) + "".join(h["content"] for h in history)
    input_tokens = estimate_tokens(input_text) + 40
    total_context_tokens = sum(estimate_tokens(b["content"]) for b in blocks)
    if total_context_tokens + estimate_tokens(content) + sum(estimate_tokens(h["content"]) for h in history) > settings.context_budget_tokens:
        raise ApiError(
            413,
            "context_over_budget",
            "Selected context is too large. Remove some context and try again.",
        )
    # reserve_usage locks the global cap row, then the user's period row, and
    # stays locked until the commit below. A competing request waits and then
    # re-reads the committed reservation.
    usage = reserve_usage(db, user.id, "chat", settings, model, input_tokens, 512)
    usage_id = usage.id

    user_msg = Message(
        conversation_id=conv.id,
        user_id=user.id,
        role="user",
        content=content,
        status="complete",
        model_key=model["key"],
        request_id=body.request_id,
    )
    db.add(user_msg)
    try:
        db.flush()
        for b in blocks:
            db.add(
                MessageContext(
                    message_id=user_msg.id,
                    kind=b["kind"],
                    ref_id=b["id"],
                    label=b["label"],
                )
            )
        if not conv.title:
            conv.title = content[:60]
        conv.model_key = model["key"]
        conv.updated_at = utcnow()
        user_msg_id = user_msg.id
        db.commit()
    except IntegrityError:
        # Concurrent submission with the same request_id. The unique constraint
        # (user_id, request_id) lets exactly one transaction insert the message.
        db.rollback()
        existing = (
            db.query(Message)
            .filter(Message.user_id == user.id, Message.request_id == body.request_id)
            .one_or_none()
            if body.request_id
            else None
        )
        if existing is None:
            raise ApiError(409, "duplicate_request", "This request conflicts with another request.")
        return _replay_or_in_progress(db, conv.id, existing)

    assistant_id = str(uuid.uuid4())
    locale = user.locale
    gateway = app.state.gateway
    session_factory = app.state.session_factory
    timeout_seconds = settings.provider_timeout_seconds

    def event_stream():
        gen_db = session_factory()
        partial = ""
        started = time.monotonic()
        try:
            gen_db.add(
                Message(
                    id=assistant_id,
                    conversation_id=conv_id,
                    user_id=user.id,
                    role="assistant",
                    content="",
                    status="incomplete",
                    model_key=model["key"],
                )
            )
            gen_db.commit()
            yield sse("start", {"conversation_id": conv_id, "message_id": assistant_id, "model_key": model["key"]})
            req = build_request(model, history, content, blocks, locale)
            try:
                for chunk in gateway.stream(req):
                    if timeout_seconds and time.monotonic() - started > timeout_seconds:
                        raise ProviderError("provider_timeout", "provider stream exceeded the time limit")
                    partial += chunk
                    row = gen_db.get(Message, assistant_id)
                    row.content = partial
                    gen_db.commit()
                    yield sse("delta", {"message_id": assistant_id, "text": chunk})
            except ProviderError as exc:
                row = gen_db.get(Message, assistant_id)
                row.content = partial
                row.status = "incomplete" if partial else "error"
                gen_db.commit()
                # Unknown billing outcome is not treated as free. Only a missing
                # adapter proves that no provider call was made.
                if exc.code == "provider_not_configured":
                    release_usage(gen_db, gen_db.get(UsageEvent, usage_id))
                else:
                    mark_usage_unknown(gen_db, gen_db.get(UsageEvent, usage_id))
                gen_db.commit()
                code = "provider_unavailable" if exc.code in (
                    "provider_unavailable",
                    "provider_not_configured",
                    "provider_rate_limited",
                    "provider_timeout",
                ) else "provider_error"
                yield sse("error", {"code": code, "message_key": "errors.ai_unavailable", "retryable": True})
                return
            except Exception:
                gen_db.rollback()
                row = gen_db.get(Message, assistant_id)
                if row is not None:
                    row.content = partial
                    row.status = "incomplete" if partial else "error"
                mark_usage_unknown(gen_db, gen_db.get(UsageEvent, usage_id))
                gen_db.commit()
                yield sse("error", {"code": "provider_error", "message_key": "errors.ai_unavailable", "retryable": True})
                return
            output_tokens = estimate_tokens(partial)
            row = gen_db.get(Message, assistant_id)
            row.content = partial
            row.status = "complete"
            row.input_tokens = input_tokens
            row.output_tokens = output_tokens
            um = gen_db.get(Message, user_msg_id)
            um.input_tokens = input_tokens
            settle_usage(gen_db, gen_db.get(UsageEvent, usage_id), model, input_tokens, output_tokens)
            c = gen_db.get(Conversation, conv_id)
            c.updated_at = utcnow()
            gen_db.commit()
            yield sse("usage", {"input_tokens": input_tokens, "output_tokens": output_tokens})
            yield sse("complete", {"message_id": assistant_id, "status": "complete"})
        except GeneratorExit:
            # Client disconnect. The provider may have produced (and charged for)
            # more than the partial text, so keep the authorized estimate.
            try:
                row = gen_db.get(Message, assistant_id)
                if row is not None and row.status == "incomplete":
                    row.content = partial
                    mark_usage_unknown(gen_db, gen_db.get(UsageEvent, usage_id))
                    gen_db.commit()
            finally:
                raise
        except Exception:
            # Unexpected failure while setting up the assistant message.
            try:
                gen_db.rollback()
                mark_usage_unknown(gen_db, gen_db.get(UsageEvent, usage_id))
                gen_db.commit()
            except Exception:
                pass
            yield sse("error", {"code": "provider_error", "message_key": "errors.ai_unavailable", "retryable": True})
        finally:
            gen_db.close()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
