# Case status state machine. Illegal transitions raise ValueError.
ALLOWED_TRANSITIONS = {
    "DRAFT": {"TRIAGED", "CLOSED"},
    "TRIAGED": {"AWAITING_REVIEW", "RESCUE", "CLOSED"},
    "AWAITING_REVIEW": {"REVIEWED", "RESCUE", "CLOSED"},
    "REVIEWED": {"RESCUE", "CLOSED"},
    "RESCUE": {"HANDOFF_PREPARED", "CLOSED"},
    "HANDOFF_PREPARED": {"CLOSED"},
    "CLOSED": set(),
}


def can_transition(current: str, new: str) -> bool:
    if current == new:
        return True
    return new in ALLOWED_TRANSITIONS.get(current, set())


def transition(current: str, new: str) -> str:
    if not can_transition(current, new):
        raise ValueError(f"Illegal state transition: {current} -> {new}")
    return new