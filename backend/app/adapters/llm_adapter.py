import json
import httpx
from app.config import settings
from app.adapters.heuristic_adapter import HeuristicAdapter


class LLMAdapter:
    """
    Optional OpenAI-compatible adapter. On timeout/invalid JSON, caller should retry once then fallback.
    This class raises exceptions to signal failure for bounded retry handling.
    """
    def __init__(self):
        self.api_key = settings.llm_api_key
        self.base_url = settings.llm_base_url.rstrip("/") if settings.llm_base_url else ""
        self.model = settings.llm_model or "gpt-4o-mini"

    def extract(self, redacted_text: str) -> dict:
        if not self.api_key or not self.base_url:
            raise RuntimeError("LLM not configured")

        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You extract scam indicators only. Return strict JSON with keys: "
                        "request_type, urgency_detected, asks_for_pin, asks_for_otp, unknown_payee, "
                        "claims_authority, remote_access_requested, apk_install_requested, evidence_spans, extraction_confidence. "
                        "No verdict. No advice. JSON only."
                    ),
                },
                {"role": "user", "content": redacted_text[:4000]},
            ],
            "temperature": 0,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        with httpx.Client(timeout=8.0) as client:
            r = client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
        content = data["choices"][0]["message"]["content"]
        # Parse JSON strictly
        parsed = json.loads(content)
        # Minimal validation
        required = [
            "request_type", "urgency_detected", "asks_for_pin", "asks_for_otp",
            "unknown_payee", "claims_authority", "remote_access_requested",
            "apk_install_requested", "evidence_spans", "extraction_confidence"
        ]
        for k in required:
            if k not in parsed:
                raise ValueError(f"Missing key: {k}")
        return parsed