from enum import Enum

class SessionState(Enum):
    """What the session is waiting for. Branch on this to decide what to show."""

    WAITING_FOR_WEIGHT = "waiting_for_weight"
    """Before a set: call set_weight() with the typed-in or OCR-read weight (or None)."""
    IN_SET = "in_set"
    """During a set: call record_rep() for every rep the detector sees, end_set() when the user moves on."""
    RESTING = "resting"
    """During a rest: show rest_seconds_left, call end_rest() when it reaches 0 or the user skips."""
    FINISHED = "finished"
    """Every plan item is done: get the performance report with report()."""

class SessionStateError(ValueError):
    """A session method was called in the wrong state. str(error) is ready-to-display English text."""
