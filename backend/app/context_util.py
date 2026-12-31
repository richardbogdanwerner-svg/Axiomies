"""Context selection helpers: only the user's own selected items are used."""
from __future__ import annotations

from sqlalchemy.orm import Session

from .deps import ApiError
from .gateway import estimate_tokens
from .models import Document, Note


def resolve_context(
    db: Session, user_id: str, document_ids: list[str] | None, note_ids: list[str] | None
) -> list[dict]:
    blocks: list[dict] = []
    for doc_id in document_ids or []:
        doc = db.get(Document, doc_id)
        if doc is None or doc.user_id != user_id:
            raise ApiError(404, "not_found", "Not found.")
        if doc.status != "ready":
            raise ApiError(409, "document_not_ready", "The document is not ready yet.")
        blocks.append(
            {
                "kind": "document",
                "id": doc.id,
                "label": doc.filename,
                "content": doc.text or "",
            }
        )
    for note_id in note_ids or []:
        note = db.get(Note, note_id)
        if note is None or note.user_id != user_id:
            raise ApiError(404, "not_found", "Not found.")
        blocks.append(
            {
                "kind": "note",
                "id": note.id,
                "label": note.title or "Untitled note",
                "content": note.body or "",
            }
        )
    return blocks


def budget_summary(blocks: list[dict], budget_tokens: int) -> dict:
    items = []
    total = 0
    for b in blocks:
        tokens = estimate_tokens(b["content"])
        total += tokens
        items.append(
            {
                "kind": b["kind"],
                "id": b["id"],
                "label": b["label"],
                "chars": len(b["content"]),
                "estimated_tokens": tokens,
            }
        )
    return {
        "items": items,
        "total_estimated_tokens": total,
        "budget_tokens": budget_tokens,
        "fits": total <= budget_tokens,
    }
