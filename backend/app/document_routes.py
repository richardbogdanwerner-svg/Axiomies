"""Document upload, processing status, deletion, and context preview (contract 6)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, Request, Response, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .context_util import budget_summary, resolve_context
from .deps import ApiError, current_user, get_db
from .models import Document, Job, User

router = APIRouter(prefix="/v1", tags=["documents"])


def detect_document_type(data: bytes, filename: str) -> str:
    """Verify the type from content, not only the extension (DOC-01)."""
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    suffix = ("." + filename.rsplit(".", 1)[-1].lower()) if "." in filename else ""
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        raise ApiError(415, "unsupported_file_type", "Only PDF (text layer), TXT, and Markdown are supported.")
    if suffix in (".md", ".markdown"):
        return "text/markdown"
    if suffix == ".txt":
        return "text/plain"
    raise ApiError(415, "unsupported_file_type", "Only PDF (text layer), TXT, and Markdown are supported.")


def doc_out(doc: Document, include_preview: bool = False) -> dict:
    out = {
        "id": doc.id,
        "filename": doc.filename,
        "content_type": doc.content_type,
        "size_bytes": doc.size_bytes,
        "status": doc.status,
        "error": doc.error,
        "created_at": doc.created_at.isoformat(),
    }
    if include_preview and doc.status == "ready":
        out["char_count"] = len(doc.text or "")
        out["text_preview"] = (doc.text or "")[:200]
    return out


def owned_document(db: Session, user_id: str, doc_id: str) -> Document:
    doc = db.get(Document, doc_id)
    if doc is None or doc.user_id != user_id:
        raise ApiError(404, "not_found", "Not found.")
    return doc


@router.post("/documents", status_code=201)
def upload_document(
    request: Request,
    file: UploadFile = File(...),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    settings = request.app.state.settings
    data = file.file.read(settings.max_upload_bytes + 1)
    if len(data) > settings.max_upload_bytes:
        raise ApiError(413, "file_too_large", "The file is too large.")
    filename = (file.filename or "upload").replace("\\", "/").split("/")[-1][:255]
    content_type = detect_document_type(data, filename)
    doc_id = str(uuid.uuid4())
    key = f"documents/{user.id}/{doc_id}"
    request.app.state.store.put(key, data)
    doc = Document(
        id=doc_id,
        user_id=user.id,
        filename=filename,
        content_type=content_type,
        size_bytes=len(data),
        status="queued",
        object_key=key,
    )
    db.add(doc)
    db.add(Job(user_id=user.id, kind="document_process", payload={"document_id": doc_id}))
    db.commit()
    return {"id": doc.id, "status": "queued"}


@router.get("/documents")
def list_documents(
    user: User = Depends(current_user), db: Session = Depends(get_db), limit: int = 20
):
    limit = max(1, min(limit, 100))
    rows = (
        db.query(Document)
        .filter(Document.user_id == user.id)
        .order_by(Document.created_at.desc())
        .limit(limit)
        .all()
    )
    return {"items": [doc_out(d) for d in rows]}


@router.get("/documents/{doc_id}")
def get_document(doc_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return doc_out(owned_document(db, user.id, doc_id), include_preview=True)


@router.delete("/documents/{doc_id}", status_code=204)
def delete_document(
    doc_id: str,
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    doc = owned_document(db, user.id, doc_id)
    request.app.state.store.delete(doc.object_key)
    db.delete(doc)
    db.commit()
    return Response(status_code=204)


class ContextPreviewBody(BaseModel):
    document_ids: list[str] = []
    note_ids: list[str] = []


@router.post("/context/preview")
def context_preview(
    body: ContextPreviewBody,
    request: Request,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    settings = request.app.state.settings
    blocks = resolve_context(db, user.id, body.document_ids, body.note_ids)
    return budget_summary(blocks, settings.context_budget_tokens)
