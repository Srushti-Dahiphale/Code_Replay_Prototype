from typing import Protocol


class ExtractionAdapter(Protocol):
    """Adapter interface: returns candidate extraction only (never verdict)."""
    def extract(self, redacted_text: str) -> dict: ...