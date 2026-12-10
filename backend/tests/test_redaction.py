from app.policy.redaction import redact_text


def test_redaction_masks_secrets():
    txt = "My OTP is 123456 and PIN=9999 card 4111 1111 1111 1111"
    red, markers = redact_text(txt)
    assert "123456" not in red
    assert "9999" not in red
    assert "[REDACTED" in red
    assert len(markers) >= 1