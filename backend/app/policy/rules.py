from app.policy.redaction import redact_text

RULES_VERSION = "rules-2025.1"
POLICY_VERSION = "policy-2025.1"

HIGH_RISK_KEYWORDS = [
    "pin", "otp", "one time password", "cvv", "password", "install apk", "apk",
    "anydesk", "teamviewer", "remote access", "screen share", "share screen",
    "remote control", "allow access"
]

SCAM_FAMILY_KEYWORDS = {
    "KYC_UPI_FRAUD": ["kyc", "upi", "verify account", "account blocked", "suspended"],
    "OTP_FRAUD": ["otp", "one-time", "verification code"],
    "REMOTE_ACCESS_FRAUD": ["anydesk", "teamviewer", "remote", "screen share", "apk"],
    "AUTHORITY_IMPERSONATION": ["police", "customs", "income tax", "bank officer", "official"],
}


def independent_high_risk_scan(text: str) -> list[str]:
    """Independent keyword scan so hostile model cannot suppress high-risk cues."""
    t = (text or "").lower()
    hits = []
    for kw in HIGH_RISK_KEYWORDS:
        if kw in t:
            hits.append(f"HIGH_RISK_KEYWORD:{kw}")
    return hits


def match_scam_families(text: str) -> list[str]:
    t = (text or "").lower()
    families = []
    for fam, kws in SCAM_FAMILY_KEYWORDS.items():
        if any(k in t for k in kws):
            families.append(fam)
    return families