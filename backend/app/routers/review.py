from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.deps import get_db, get_actor_id, require_user
from app.schemas import ReviewIn
from app.services.review_service import get_queue, submit_review
from app.repositories.repo import get_case

router = APIRouter(prefix="/api/v1", tags=["review"])


@router.get("/review/queue")
def review_queue(db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    u = require_user(db, actor_id)
    if u.role != "reviewer":
        raise HTTPException(status_code=403, detail="Reviewer role required")
    return get_queue(db, actor_id)


@router.post("/review/{case_id}")
def review_case(case_id: str, payload: ReviewIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    u = require_user(db, actor_id)
    if u.role != "reviewer":
        raise HTTPException(status_code=403, detail="Reviewer role required")
    if payload.reviewer_id != actor_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    rec = submit_review(db, actor_id, case_id, payload.decision, payload.note)
    return {"review_id": rec.id, "case_id": case_id, "decision": rec.decision}