from fastapi import Header, HTTPException
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.repositories.repo import get_user


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_actor_id(x_actor_id: str = Header(default="", alias="X-Actor-Id")) -> str:
    if not x_actor_id or not x_actor_id.strip():
        raise HTTPException(status_code=401, detail="Missing X-Actor-Id header")
    return x_actor_id.strip()


def require_user(db: Session, actor_id: str):
    u = get_user(db, actor_id)
    if not u:
        raise HTTPException(status_code=401, detail="Unknown actor")
    return u