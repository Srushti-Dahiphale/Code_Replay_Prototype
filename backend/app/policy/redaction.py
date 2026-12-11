import re

# Redaction patterns: OTP/PIN, card numbers, CVV, passwords, long digit runs.
OTP_PIN_RE = re.compile(r"(?i)\b(otp|pin|cvv|password|passwd|secret)\b(?:\s+is)?\s*[:=]?\s*\d{3,8}")
CARD_RE = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
LONG_DIGITS_RE = re.compile(r"\b\d{10,}\b")
PASSWORD_ASSIGN_RE = re.compile(r"(?i)(password|passwd|pin|otp)(?:\s+is\s+|[:=]\s*)\S+")


def redact_text(text: str) -> tuple[str, list[str]]:
    """Redact sensitive values. Returns (redacted_text, markers_found)."""
    markers: list[str] = []
    out = text or ""

    if OTP_PIN_RE.search(out):
        markers.append("OTP_PIN_CUE")
        out = OTP_PIN_RE.sub("[REDACTED_SECRET]", out)

    if PASSWORD_ASSIGN_RE.search(out):
        markers.append("PASSWORD_ASSIGN")
        out = PASSWORD_ASSIGN_RE.sub(lambda m: f"{m.group(1)}=[REDACTED]", out)

    card_matches = CARD_RE.findall(out)
    if card_matches:
        markers.append("CARD_LIKE")
        out = CARD_RE.sub("[REDACTED_CARD]", out)

    long_matches = LONG_DIGITS_RE.findall(out)
    if long_matches:
        markers.append("LONG_DIGIT_RUN")
        out = LONG_DIGITS_RE.sub("[REDACTED_DIGITS]", out)

    return out, sorted(set(markers))