from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, Text, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from app.db import Base
import uuid


def utcnow():
    return datetime.now(timezone.utc)


def gen_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(128))
    role: Mapped[str] = mapped_column(String(32))  # user|helper|reviewer
    preferred_language: Mapped[str] = mapped_column(String(16), default="en")


class Case(Base):
    __tablename__ = "cases"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: gen_id("case"))
    owner_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(32), default="DRAFT")
    incident_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    language: Mapped[str] = mapped_column(String(16), default="en")
    redacted_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_verdict: Mapped[str | None] = mapped_column(String(32), nullable=True)
    risk_level: Mapped[str | None] = mapped_column(String(16), nullable=True)
    review_required: Mapped[bool] = mapped_column(Boolean, default=False)
    assigned_reviewer_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    amount: Mapped[str | None] = mapped_column(String(128), nullable=True)
    transaction_reference: Mapped[str | None] = mapped_column(String(256), nullable=True)
    occurred_at: Mapped[str | None] = mapped_column(String(128), nullable=True)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Consent(Base):
    __tablename__ = "consents"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: gen_id("cons"))
    user_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id"))
    case_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("cases.id"), nullable=True)
    purpose: Mapped[str] = mapped_column(String(64))
    granted: Mapped[bool] = mapped_column(Boolean)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    version: Mapped[str] = mapped_column(String(32), default="v1")


class Evidence(Base):
    __tablename__ = "evidence"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: gen_id("ev"))
    case_id: Mapped[str] = mapped_column(String(64), ForeignKey("cases.id"))
    file_type: Mapped[str] = mapped_column(String(128))
    sha256: Mapped[str] = mapped_column(String(64))
    captured_at: Mapped[str] = mapped_column(String(128))
    storage_reference: Mapped[str] = mapped_column(Text)


class TriageResult(Base):
    __tablename__ = "triage_results"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: gen_id("tri"))
    case_id: Mapped[str] = mapped_column(String(64), ForeignKey("cases.id"))
    verdict: Mapped[str] = mapped_column(String(32))
    risk_level: Mapped[str] = mapped_column(String(16))
    reason_codes: Mapped[list] = mapped_column(JSON)
    rules_version: Mapped[str] = mapped_column(String(32))
    model_version: Mapped[str] = mapped_column(String(64))
    mode: Mapped[str] = mapped_column(String(32))
    confidence_band: Mapped[str] = mapped_column(String(16))
    extraction: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ReviewRecord(Base):
    __tablename__ = "review_records"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: gen_id("rev"))
    case_id: Mapped[str] = mapped_column(String(64), ForeignKey("cases.id"))
    reviewer_id: Mapped[str] = mapped_column(String(64), ForeignKey("users.id"))
    decision: Mapped[str] = mapped_column(String(64))
    note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: gen_id("aud"))
    case_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    actor_id: Mapped[str] = mapped_column(String(64))
    event_type: Mapped[str] = mapped_column(String(128))
    meta: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SyncEvent(Base):
    __tablename__ = "sync_events"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: gen_id("syn"))
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True)
    actor_id: Mapped[str] = mapped_column(String(64))
    event_type: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)