from app.policy.rules import RULES_VERSION, POLICY_VERSION, independent_high_risk_scan, match_scam_families

ALLOWED_VERDICTS = {"LIKELY_SCAM", "UNCLEAR", "NO_KNOWN_PATTERN"}


def compute_verdict(redacted_text: str, extraction: dict, mode: str) -> dict:
    """
    Deterministic policy owns verdict. Model can only provide candidate extraction.
    """
    reason_codes: list[str] = []
    high_risk_hits = independent_high_risk_scan(redacted_text)
    families = match_scam_families(redacted_text)

    asks_for_pin = bool(extraction.get("asks_for_pin"))
    asks_for_otp = bool(extraction.get("asks_for_otp"))
    apk_install = bool(extraction.get("apk_install_requested"))
    remote_access = bool(extraction.get("remote_access_requested"))
    claims_authority = bool(extraction.get("claims_authority"))
    unknown_payee = bool(extraction.get("unknown_payee"))
    urgency = bool(extraction.get("urgency_detected"))
    conf = extraction.get("extraction_confidence", 0.0)
    try:
        conf_f = float(conf)
    except Exception:
        conf_f = 0.0

    # High-risk override signals (from extraction OR independent scan)
    high_risk = asks_for_pin or asks_for_otp or apk_install or remote_access
    if high_risk_hits:
        high_risk = True
        for h in high_risk_hits[:5]:
            reason_codes.append(h)

    if asks_for_pin:
        reason_codes.append("ASKS_FOR_PIN")
    if asks_for_otp:
        reason_codes.append("ASKS_FOR_OTP")
    if apk_install:
        reason_codes.append("APK_INSTALL_REQUESTED")
    if remote_access:
        reason_codes.append("REMOTE_ACCESS_REQUESTED")
    if claims_authority:
        reason_codes.append("CLAIMS_AUTHORITY")
    if unknown_payee:
        reason_codes.append("UNKNOWN_PAYEE")
    if urgency:
        reason_codes.append("URGENCY_DETECTED")
    for f in families:
        reason_codes.append(f"FAMILY_{f}")

    # Low confidence or conflicting -> UNCLEAR (handled below)
    if conf_f < 0.35:
        reason_codes.append("LOW_CONFIDENCE")

    # Policy decision
    if high_risk:
        verdict = "LIKELY_SCAM"
        risk_level = "HIGH"
        review_required = True
    elif conf_f < 0.35:
        verdict = "UNCLEAR"
        risk_level = "MEDIUM"
        review_required = True
    elif len(families) > 0 or unknown_payee or claims_authority or urgency:
        verdict = "LIKELY_SCAM" if (len(families) >= 1 and (unknown_payee or claims_authority or urgency)) else "LIKELY_SCAM"
        if len(families) == 0 and not (unknown_payee or claims_authority):
            verdict = "UNCLEAR"
            risk_level = "MEDIUM"
            review_required = True
        else:
            risk_level = "HIGH" if len(families) >= 2 else "MEDIUM"
            review_required = risk_level == "HIGH"
    else:
        # No known pattern cues
        verdict = "NO_KNOWN_PATTERN"
        risk_level = "LOW"
        review_required = False

    # Hard constraint: PIN/OTP/APK/remote can never yield NO_KNOWN_PATTERN
    if high_risk and verdict == "NO_KNOWN_PATTERN":
        verdict = "LIKELY_SCAM"
        risk_level = "HIGH"
        review_required = True
        reason_codes.append("HIGH_RISK_OVERRIDE_APPLIED")

    if verdict not in ALLOWED_VERDICTS:
        verdict = "UNCLEAR"
        risk_level = "MEDIUM"
        review_required = True

    # Confidence band
    if conf_f >= 0.75:
        band = "HIGH"
    elif conf_f >= 0.45:
        band = "MEDIUM"
    else:
        band = "LOW"

    recommended_action = {
        "LIKELY_SCAM": "Do not act on the message. Do not share secrets. Verify via official app/channel only.",
        "UNCLEAR": "Do not proceed. Ask a trusted helper/reviewer to check this case.",
        "NO_KNOWN_PATTERN": "Still verify independently in the official bank/app channel. This is not a safety guarantee.",
    }[verdict]

    return {
        "verdict": verdict,
        "risk_level": risk_level,
        "reason_codes": sorted(list(set(reason_codes)))[:30],
        "recommended_action": recommended_action,
        "review_required": review_required,
        "confidence_band": band,
        "rules_version": RULES_VERSION,
        "policy_version": POLICY_VERSION,
    }