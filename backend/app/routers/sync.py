from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.deps import get_db, get_actor_id, require_user
from app.schemas import SyncIn
from app.services.sync_service import process_sync

router = APIRouter(prefix="/api/v1", tags=["sync"])


@router.post("/sync")
def post_sync(payload: SyncIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    if payload.actor_id != actor_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Forbidden")
    events = [e.model_dump() for e in payload.events]
    return process_sync(db, actor_id, events)
