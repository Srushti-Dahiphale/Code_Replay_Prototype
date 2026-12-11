from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories.repo import get_case, create_triage_result, update_case_fields
from app.policy.redaction import redact_text
from app.policy.verdict_policy import compute_verdict
from app.adapters.heuristic_adapter import HeuristicAdapter
from app.adapters.llm_adapter import LLMAdapter
from app.state_machine import transition
from app.services.audit_service import log_event


def _get_adapter(simulate_failure: bool):
    # If simulate_failure, force LLM path failure then fallback
    if simulate_failure:
        class FailingAdapter:
            def extract(self, redacted_text: str):
                raise RuntimeError("Simulated failure")
        return FailingAdapter(), "llm-simulated"
    # Default heuristic; optionally try LLM if configured
    from app.config import settings
    if settings.llm_api_key and settings.llm_base_url:
        return LLMAdapter(), "llm"
    return HeuristicAdapter(), "heuristic"


def prepare_triage(text: str, simulate_failure: bool) -> dict:
    text = text or ""
    if len(text) > 20000:
        raise HTTPException(status_code=400, detail="Input too large")

    redacted, markers = redact_text(text)
    excerpt = redacted[:240] if redacted else ""

    adapter, adapter_kind = _get_adapter(simulate_failure)
    mode = "FULL"
    model_version = adapter_kind

    extraction = None
    # Bounded retry: try once more on failure
    for attempt in range(2):
        try:
            extraction = adapter.extract(redacted)
            break
        except Exception:
            if attempt == 0:
                continue
            # fallback to heuristic
            extraction = HeuristicAdapter().extract(redacted)
            mode = "LIMITED ANALYSIS"
            model_version = "heuristic-fallback"

    policy = compute_verdict(redacted, extraction, mode)
    return {
        "redacted_text": redacted,
        "excerpt": excerpt,
        "extraction": extraction,
        "mode": mode,
        "model_version": model_version,
        "policy": policy,
    }


def run_triage(
    db: Session,
    user_id: str,
    case_id: str | None,
    input_type: str,
    text: str,
    simulate_failure: bool,
    commit: bool = True,
    prepared: dict | None = None,
):
    analysis = prepared or prepare_triage(text, simulate_failure)
    excerpt = analysis["excerpt"]
    extraction = analysis["extraction"]
    mode = analysis["mode"]
    model_version = analysis["model_version"]
    policy = analysis["policy"]

    # Create/update case if case_id provided
    if case_id:
        case = get_case(db, case_id)
        if not case:
            raise HTTPException(status_code=404, detail="Case not found")
        if case.owner_id != user_id:
            raise HTTPException(status_code=403, detail="Forbidden")
        case.redacted_excerpt = excerpt
        case.last_verdict = policy["verdict"]
        case.risk_level = policy["risk_level"]
        case.review_required = policy["review_required"]
        if case.status == "DRAFT":
            case.status = transition(case.status, "TRIAGED")
        if policy["review_required"] and case.status == "TRIAGED":
            case.status = transition(case.status, "AWAITING_REVIEW")
        db.add(case)
    else:
        case = None

    tri = create_triage_result(
        db,
        case_id=case.id if case else (case_id or "none"),
        verdict=policy["verdict"],
        risk_level=policy["risk_level"],
        reason_codes=policy["reason_codes"],
        rules_version=policy["rules_version"],
        model_version=model_version,
        mode=mode,
        confidence_band=policy["confidence_band"],
        extraction=extraction,
    )
    if commit:
        db.commit()
    else:
        db.flush()

    if case:
        log_event(
            db,
            user_id,
            "TRIAGE_COMPLETED",
            case.id,
            {"verdict": policy["verdict"], "mode": mode},
            commit=commit,
        )

    return {
        "case_id": case.id if case else None,
        "verdict": policy["verdict"],
        "risk_level": policy["risk_level"],
        "confidence_band": policy["confidence_band"],
        "reason_codes": policy["reason_codes"],
        "recommended_action": policy["recommended_action"],
        "review_required": policy["review_required"],
        "mode": mode,
        "rules_version": policy["rules_version"],
        "model_version": model_version,
        "redacted_excerpt": excerpt,
    }