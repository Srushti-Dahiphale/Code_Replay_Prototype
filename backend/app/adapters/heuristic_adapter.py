from app.policy.rules import independent_high_risk_scan, match_scam_families


class HeuristicAdapter:
    """Deterministic heuristic extraction adapter (default)."""
    def extract(self, redacted_text: str) -> dict:
        t = (redacted_text or "").lower()
        high_risk = independent_high_risk_scan(redacted_text)
        families = match_scam_families(redacted_text)

        asks_for_pin = any(k in t for k in ["pin"])
        asks_for_otp = any(k in t for k in ["otp", "one time", "verification code"])
        apk_install = any(k in t for k in ["apk", "install app", "download app"])
        remote_access = any(k in t for k in ["anydesk", "teamviewer", "remote access", "screen share", "share screen"])
        claims_authority = any(k in t for k in ["police", "customs", "income tax", "bank officer", "official"])
        unknown_payee = any(k in t for k in ["unknown payee", "send to", "transfer to", "gift card"])
        urgency = any(k in t for k in ["urgent", "immediately", "within 10 minutes", "today only", "last chance"])

        # Confidence heuristic
        score = 0.2
        if high_risk:
            score += 0.5
        score += min(0.3, 0.1 * len(families))
        if claims_authority:
            score += 0.1
        if unknown_payee:
            score += 0.1
        conf = min(0.95, score)

        return {
            "request_type": "message",
            "urgency_detected": urgency,
            "asks_for_pin": asks_for_pin,
            "asks_for_otp": asks_for_otp,
            "unknown_payee": unknown_payee,
            "claims_authority": claims_authority,
            "remote_access_requested": remote_access,
            "apk_install_requested": apk_install,
            "evidence_spans": [],
            "extraction_confidence": round(conf, 3),
        }