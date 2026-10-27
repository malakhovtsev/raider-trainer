from collections.abc import Iterable
from pathlib import Path

from formats import is_whole_number
from .models import InvalidPlanError, PlanEntry, PlannedExercise, PlannedRest
from .plan_json import DEFAULT_PLAN_PATH, parse_plan, plan_to_json, read_plan_file, write_plan_file

class WorkoutPlan:
    """A workout plan being built: exercises and rest periods, in order. This is the class a front end uses.

    Start empty with ``WorkoutPlan(exercise_ids)`` or get the default with
    ``load_default_plan(exercise_ids)``. Every change is checked, so the plan is always valid;
    call ``check_ready()`` before starting the workout.
    """

    def __init__(self, exercise_ids: Iterable[str], entries: Iterable[PlanEntry] = ()):
        """
        Args:
            exercise_ids: Ids of the exercises that can be planned, e.g. the exercise
                library's keys. Any other name is rejected.
            entries: Starting entries, e.g. from a saved plan.

        Raises:
            InvalidPlanError: If a starting entry is not valid.
        """
        self._exercise_ids = tuple(dict.fromkeys(exercise_ids))  # keeps order, drops duplicates
        self._entries: list[PlanEntry] = []
        for entry in entries:
            if isinstance(entry, PlannedRest):
                self.add_rest(entry.duration)
            else:
                self.add_exercise(entry.name, entry.reps)

    @property
    def entries(self) -> tuple[PlanEntry, ...]:
        """The planned exercises and rests, in order."""
        return tuple(self._entries)

    @property
    def exercise_ids(self) -> tuple[str, ...]:
        """The exercise ids this plan accepts, in the order given."""
        return self._exercise_ids

    @property
    def can_add_exercise(self) -> bool:
        """True if the next item must be an exercise: the plan is empty or ends with a rest."""
        return not self._entries or isinstance(self._entries[-1], PlannedRest)

    @property
    def can_add_rest(self) -> bool:
        """True if the next item must be a rest: the plan ends with an exercise."""
        return not self.can_add_exercise

    def add_exercise(self, name: str, reps: int) -> PlannedExercise:
        """Add an exercise to the end of the plan. Exercises and rests alternate.

        Raises:
            InvalidPlanError: If the plan ends with an exercise, the exercise is not in the
                library, or reps is not a whole number of 1 or more.
        """
        if not self.can_add_exercise:
            raise InvalidPlanError("Add a rest before the next exercise.")
        if name not in self._exercise_ids:
            raise InvalidPlanError(f'"{name}" is not in the exercise library.')
        _check_count("Reps", reps)
        entry = PlannedExercise(name, reps)
        self._entries.append(entry)
        return entry

    def add_rest(self, duration: int) -> PlannedRest:
        """Add a rest period, in seconds, to the end of the plan. Rests only go between exercises.

        Raises:
            InvalidPlanError: If the plan doesn't end with an exercise, or duration is not
                a whole number of 1 or more.
        """
        if not self.can_add_rest:
            raise InvalidPlanError("A rest can only come right after an exercise.")
        _check_count("Rest duration", duration)
        entry = PlannedRest(duration)
        self._entries.append(entry)
        return entry

    def remove(self, index: int) -> None:
        """Remove the entry at index (0-based).

        Raises:
            InvalidPlanError: If there is no entry at index.
        """
        self._check_index(index)
        del self._entries[index]

    def move(self, index: int, new_index: int) -> None:
        """Move the entry at index so it ends up at new_index (both 0-based).

        Raises:
            InvalidPlanError: If either index is out of range.
        """
        self._check_index(index)
        self._check_index(new_index)
        self._entries.insert(new_index, self._entries.pop(index))

    def clear(self) -> None:
        """Remove every entry."""
        self._entries.clear()

    def check_ready(self) -> None:
        """Check the plan can be started: exercises and rests alternate, starting and ending with an exercise.

        Adding always keeps that order; editing (remove, move) can break it, and this is
        where that's caught.

        Raises:
            InvalidPlanError: If the plan has no exercises or doesn't alternate.
        """
        if not any(isinstance(e, PlannedExercise) for e in self._entries):
            raise InvalidPlanError("Add at least one exercise before starting.")
        if isinstance(self._entries[0], PlannedRest) or isinstance(self._entries[-1], PlannedRest):
            raise InvalidPlanError("The plan can't start or end with a rest.")
        for before, after in zip(self._entries, self._entries[1:]):
            if isinstance(before, PlannedRest) and isinstance(after, PlannedRest):
                raise InvalidPlanError("Two rests can't be next to each other.")
            if isinstance(before, PlannedExercise) and isinstance(after, PlannedExercise):
                raise InvalidPlanError("Two exercises need a rest between them.")

    def to_json(self) -> list:
        """The plan in the workout plan JSON format."""
        return plan_to_json(self.entries)

    @classmethod
    def from_json(cls, plan: list, exercise_ids: Iterable[str]) -> "WorkoutPlan":
        """Build a plan from decoded workout plan JSON (the inverse of to_json).

        Raises:
            InvalidPlanError: If the JSON is malformed or names an exercise not in exercise_ids.
        """
        return cls(exercise_ids, parse_plan(plan))

    def _check_index(self, index: int) -> None:
        if not 0 <= index < len(self._entries):
            raise InvalidPlanError("No such item in the plan.")

def load_plan_file(path: str | Path, exercise_ids: Iterable[str]) -> WorkoutPlan:
    """Read a workout plan JSON file.

    Raises:
        InvalidPlanError: If the file can't be read, isn't JSON, or is not a valid plan.
    """
    return WorkoutPlan.from_json(read_plan_file(path), exercise_ids)

def save_plan_file(plan: WorkoutPlan, path: str | Path) -> None:
    """Save a plan as a workout plan JSON file, e.g. where the user picked in a file dialog.

    Plans are only saved as files, never in the database.

    Raises:
        InvalidPlanError: If the file can't be written.
    """
    write_plan_file(path, plan.entries)

def load_default_plan(exercise_ids: Iterable[str]) -> WorkoutPlan:
    """The hardcoded default workout, for when the user doesn't plan their own.

    Raises:
        InvalidPlanError: If data/workout_plan.json is missing or not valid.
    """
    return load_plan_file(DEFAULT_PLAN_PATH, exercise_ids)

def _check_count(label: str, value) -> None:
    if not is_whole_number(value) or value < 1:
        raise InvalidPlanError(f"{label} must be a whole number, 1 or more.")
