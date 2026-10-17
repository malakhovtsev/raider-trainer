from dataclasses import dataclass

@dataclass(frozen=True)
class PlannedExercise:
    """One exercise in a workout plan.

    Attributes:
        name: Exercise id from the exercise library, e.g. "pushup".
        reps: Full-range reps to do, 1 or more.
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

class InvalidPlanError(ValueError):
    """The workout plan or a change to it is not valid. str(error) is ready-to-display English text."""
