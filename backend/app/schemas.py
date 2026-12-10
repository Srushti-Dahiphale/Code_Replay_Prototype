from pydantic import BaseModel, Field
from typing import Optional, List, Any, Literal


ConsentPurpose = Literal["TEXT_ANALYSIS", "SCREENSHOT_ANALYSIS", "VOICE_ANALYSIS", "EVIDENCE_STORAGE", "HANDOFF_EXPORT"]
VerdictType = Literal["LIKELY_SCAM", "UNCLEAR", "NO_KNOWN_PATTERN"]
ModeType = Literal["FULL", "LIMITED ANALYSIS"]


class ConsentIn(BaseModel):
    user_id: str
    case_id: Optional[str] = None
    purposes: List[ConsentPurpose]
    granted: bool
    incident_reported: bool = False


class TriageIn(BaseModel):
    user_id: str
    case_id: Optional[str] = None
    input_type: Literal["text", "screenshot", "voice"] = "text"
    text: Optional[str] = ""
    simulate_failure: bool = False
    language: str = "en"


class CaseCreateIn(BaseModel):
    owner_id: str
    incident_type: Optional[str] = None
    language: str = "en"


class CasePatchIn(BaseModel):
    incident_type: Optional[str] = None
    amount: Optional[str] = None
    transaction_reference: Optional[str] = None
    occurred_at: Optional[str] = None
    channel: Optional[str] = None
    status: Optional[str] = None


class ConfirmIn(BaseModel):
    actor_id: str
    confirmed: bool
    amount: str
    transaction_reference: str
    occurred_at: str


class HandoffIn(BaseModel):
    actor_id: str
    summary: str


class ReviewIn(BaseModel):
    reviewer_id: str
    decision: Literal["CONFIRM_SCAM", "CONFIRM_NO_PATTERN", "NEEDS_MORE_INFO", "ESCALATE"]
    note: str = ""


class SyncEventIn(BaseModel):
    idempotency_key: str
    event_type: Literal["create_case", "create_case_with_triage"]
    payload: dict


class SyncIn(BaseModel):
    actor_id: str
    events: List[SyncEventIn]
    