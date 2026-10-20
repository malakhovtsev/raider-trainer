from dataclasses import dataclass
from datetime import datetime

from formats import REST_PERIOD_NAME

@dataclass(frozen=True)
class ExerciseResult:
    """One exercise from a finished workout.

    Attributes:
        name: Exercise id, e.g. "biceps_curl".
        reps_complete: Reps done with full range of motion.
        reps_failed: Reps attempted without full range.
        weight: Weight used, or None for bodyweight exercises.
    """
    name: str
    reps_complete: int
    reps_failed: int
    weight: float | None = None

    @property
    def performance(self) -> float | None:
        """Share of full-range reps as a percentage, 0 to 100, or None if no reps were attempted.

        Computed, never stored: reps_complete / (reps_complete + reps_failed) * 100.
        """
        total = self.reps_complete + self.reps_failed
        return self.reps_complete / total * 100 if total else None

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
