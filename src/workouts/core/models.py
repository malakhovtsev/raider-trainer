from dataclasses import dataclass
from datetime import datetime

REST_PERIOD_NAME = "rest_period"

@dataclass(frozen=True)
class ExerciseResult:
    """One exercise from a finished workout.

    Attributes:
        name: Exercise id, e.g. "biceps_curl".
        reps_complete: Reps done with good form.
        reps_failed: Reps attempted but not counted.
        performance: Overall score as a percentage, 0 to 100.
        weight: Weight used, or None for bodyweight exercises.
    """
    name: str
    reps_complete: int
    reps_failed: int
    performance: float
    weight: float | None = None

@dataclass(frozen=True)
class RestPeriod:
    """A rest between exercises.

    Attributes:
        duration: Length of the rest in seconds.
    """
    duration: int

Entry = ExerciseResult | RestPeriod

@dataclass(frozen=True)
class Workout:
    """A finished workout saved for a user.

    Attributes:
        id: Unique id, used to delete the workout.
        username: The account it belongs to.
        completed_at: When it was saved (local time).
        entries: Exercises and rest periods, in the order they were done.
    """
    id: int
    username: str
    completed_at: datetime
    entries: tuple[Entry, ...]
