import pytest

from app.state_machine import transition


def test_transition_returns_new_status():
    assert transition("DRAFT", "TRIAGED") == "TRIAGED"
    assert transition("AWAITING_REVIEW", "RESCUE") == "RESCUE"


def test_transition_rejects_illegal_status():
    with pytest.raises(ValueError):
        transition("DRAFT", "HANDOFF_PREPARED")
