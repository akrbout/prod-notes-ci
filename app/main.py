import secrets

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Note, User

app = FastAPI(title="Notes App v2")

Base.metadata.create_all(bind=engine)


class NoteIn(BaseModel):
    title: str = Field(min_length=1)
    content: str = Field(max_length=1000)
    tag: str = ""


class UserIn(BaseModel):
    username: str


def current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)) -> User:
    token = authorization.removeprefix("Bearer ")
    user = db.scalar(select(User).where(User.token == token))
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


def note_out(n: Note) -> dict:
    return {"id": n.id, "title": n.title, "content": n.content, "tag": n.tag}


@app.post("/users", status_code=201)
def create_user(data: UserIn, db: Session = Depends(get_db)):
    user = User(username=data.username, token=secrets.token_hex(16))
    db.add(user)
    db.commit()
    return {"username": user.username, "token": user.token}


@app.post("/notes", status_code=201)
def create_note(data: NoteIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    note = Note(title=data.title, content=data.content, tag=data.tag, owner_id=user.id)
    db.add(note)
    db.commit()
    return note_out(note)


@app.get("/notes")
def list_notes(tag: str | None = None, search: str | None = None,
               user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = select(Note).where(Note.owner_id == user.id)
    if tag:
        q = q.where(Note.tag == tag)
    if search:
        q = q.where(Note.title.ilike(f"%{search}%"))
    return [note_out(n) for n in db.scalars(q).all()]


@app.get("/notes/{note_id}")
def get_note(note_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    note = db.scalar(select(Note).where(Note.id == note_id, Note.owner_id == user.id))
    if note is None:
        raise HTTPException(status_code=404, detail="Not found")
    return note_out(note)
