from dataclasses import dataclass

from workouts.core import REST_PERIOD_NAME

@dataclass(frozen=True)
class PlannedExercise:
    """One exercise in a workout plan.

    Attributes:
        name: Exercise id from the exercise library, e.g. "pushup".
        reps: Reps to aim for, 1 or more.
    """
    name: str
    reps: int

@dataclass(frozen=True)
class PlannedRest:
    """A rest between exercises.

    Attributes:
        duration: Length of the rest in seconds, 1 or more.
    """
    duration: int

PlanEntry = PlannedExercise | PlannedRest
