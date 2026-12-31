"""Notes endpoints with basic search and context removal (contract 7)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from .deps import ApiError, current_user, get_db
from .models import Note, StudySet, User
from .security import utcnow

router = APIRouter(prefix="/v1", tags=["notes"])


class NoteCreate(BaseModel):
    title: str = ""
    body: str = ""
    study_set_id: str | None = None


class NoteUpdate(BaseModel):
    title: str | None = None
    body: str | None = None


def note_out(note: Note) -> dict:
    return {
        "id": note.id,
        "title": note.title,
        "body": note.body,
        "study_set_id": note.study_set_id,
        "created_at": note.created_at.isoformat(),
        "updated_at": note.updated_at.isoformat(),
    }


def owned_note(db: Session, user_id: str, note_id: str) -> Note:
    note = db.get(Note, note_id)
    if note is None or note.user_id != user_id:
        raise ApiError(404, "not_found", "Not found.")
    return note


@router.get("/notes")
def list_notes(
    study_set_id: str | None = None,
    q: str | None = None,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Note).filter(Note.user_id == user.id)
    if study_set_id:
        query = query.filter(Note.study_set_id == study_set_id)
    if q:
        pattern = f"%{q}%"
        query = query.filter(or_(Note.title.ilike(pattern), Note.body.ilike(pattern)))
    rows = query.order_by(Note.updated_at.desc()).limit(100).all()
    return {"items": [note_out(n) for n in rows]}


@router.post("/notes", status_code=201)
def create_note(body: NoteCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if body.study_set_id:
        s = db.get(StudySet, body.study_set_id)
        if s is None or s.user_id != user.id:
            raise ApiError(404, "not_found", "Not found.")
    note = Note(
        user_id=user.id,
        study_set_id=body.study_set_id,
        title=body.title[:200],
        body=body.body,
    )
    db.add(note)
    db.commit()
    return note_out(note)


@router.patch("/notes/{note_id}")
def update_note(
    note_id: str, body: NoteUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    note = owned_note(db, user.id, note_id)
    if body.title is not None:
        note.title = body.title[:200]
    if body.body is not None:
        note.body = body.body
    note.updated_at = utcnow()
    db.commit()
    return note_out(note)


@router.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    note = owned_note(db, user.id, note_id)
    db.delete(note)
    db.commit()
    return Response(status_code=204)
