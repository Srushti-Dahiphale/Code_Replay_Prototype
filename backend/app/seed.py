from app.db import SessionLocal, engine, Base
from app.models import User, Case, Evidence, TriageResult
from app.policy.rules import RULES_VERSION
from datetime import datetime, timezone


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Create demo users if missing
        if not db.get(User, "user-1"):
            db.add(User(id="user-1", display_name="Demo User (Affected)", role="user", preferred_language="en"))
        if not db.get(User, "helper-1"):
            db.add(User(id="helper-1", display_name="Demo Helper", role="helper", preferred_language="en"))
        if not db.get(User, "reviewer-1"):
            db.add(User(id="reviewer-1", display_name="Demo Reviewer", role="reviewer", preferred_language="en"))
        db.commit()

        # Seed cases if none exist for user-1
        existing = db.query(Case).filter(Case.owner_id == "user-1").count()
        if existing == 0:
            # Case 1: LIKELY_SCAM (OTP/PIN request)
            c1 = Case(
                id="case_seed_likely",
                owner_id="user-1",
                status="TRIAGED",
                incident_type="UPI_FRAUD",
                language="en",
                redacted_excerpt="Share your OTP and PIN to verify KYC now...",
                last_verdict="LIKELY_SCAM",
                risk_level="HIGH",
                review_required=True,
            )
            db.add(c1)
            db.flush()
            db.add(TriageResult(
                case_id=c1.id,
                verdict="LIKELY_SCAM",
                risk_level="HIGH",
                reason_codes=["ASKS_FOR_OTP", "ASKS_FOR_PIN", "FAMILY_OTP_FRAUD", "FAMILY_KYC_UPI_FRAUD"],
                rules_version=RULES_VERSION,
                model_version="heuristic",
                mode="FULL",
                confidence_band="HIGH",
                extraction={"asks_for_otp": True, "asks_for_pin": True, "extraction_confidence": 0.95},
            ))

            # Case 2: UNCLEAR in reviewer queue
            c2 = Case(
                id="case_seed_unclear",
                owner_id="user-1",
                status="AWAITING_REVIEW",
                incident_type="UNKNOWN",
                language="en",
                redacted_excerpt="You won a prize, click link to claim...",
                last_verdict="UNCLEAR",
                risk_level="MEDIUM",
                review_required=True,
                assigned_reviewer_id="reviewer-1",
            )
            db.add(c2)
            db.flush()
            db.add(TriageResult(
                case_id=c2.id,
                verdict="UNCLEAR",
                risk_level="MEDIUM",
                reason_codes=["LOW_CONFIDENCE"],
                rules_version=RULES_VERSION,
                model_version="heuristic",
                mode="FULL",
                confidence_band="LOW",
                extraction={"extraction_confidence": 0.2},
            ))

            # Case 3: RESCUE with confirmed amount/reference and one hashed evidence
            c3 = Case(
                id="case_seed_rescue",
                owner_id="user-1",
                status="RESCUE",
                incident_type="UPI_FRAUD",
                language="en",
                redacted_excerpt="Sent money to unknown UPI after urgent call...",
                last_verdict="LIKELY_SCAM",
                risk_level="HIGH",
                review_required=False,
                amount="₹2500",
                transaction_reference="TXN123456789",
                occurred_at="2026-12-09T10:30:00Z",
                confirmed_at=datetime.now(timezone.utc),
            )
            db.add(c3)
            db.flush()
            db.add(TriageResult(
                case_id=c3.id,
                verdict="LIKELY_SCAM",
                risk_level="HIGH",
                reason_codes=["UNKNOWN_PAYEE", "URGENCY_DETECTED"],
                rules_version=RULES_VERSION,
                model_version="heuristic",
                mode="FULL",
                confidence_band="HIGH",
                extraction={"unknown_payee": True, "urgency_detected": True, "extraction_confidence": 0.9},
            ))
            db.add(Evidence(
                case_id=c3.id,
                file_type="text/plain",
                sha256="a" * 64,  # synthetic hash
                captured_at="2026-12-09T10:35:00Z",
                storage_reference="inline://synthetic",
            ))
            db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()





    