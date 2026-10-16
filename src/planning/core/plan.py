import json
from collections.abc import Iterable
from pathlib import Path

from .models import REST_PERIOD_NAME, PlanEntry, PlannedExercise, PlannedRest

# hardcoded plan in the repo-level data/ folder, used when the user doesn't plan their own
DEFAULT_PLAN_PATH = Path(__file__).parents[3] / "data" / "workout_plan.json"

EXERCISE_KEYS = {"name", "reps"}
REST_KEYS = {"name", "duration"}

class InvalidPlanError(ValueError):
    """The workout plan or a change to it is not valid. str(error) is ready-to-display English text."""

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
        self._exercise_ids = frozenset(exercise_ids)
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

    def add_exercise(self, name: str, reps: int) -> PlannedExercise:
        """Add an exercise to the end of the plan.

        Raises:
            InvalidPlanError: If the exercise is not in the library, or reps is not
                a whole number of 1 or more.
        """
        if name not in self._exercise_ids:
            raise InvalidPlanError(f'"{name}" is not in the exercise library.')
        _check_count("Reps", reps)
        entry = PlannedExercise(name, reps)
        self._entries.append(entry)
        return entry

    def add_rest(self, duration: int) -> PlannedRest:
        """Add a rest period, in seconds, to the end of the plan.

        Raises:
            InvalidPlanError: If duration is not a whole number of 1 or more.
        """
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
        """Check the plan can be started: it needs at least one exercise.

        Raises:
            InvalidPlanError: If the plan has no exercises.
        """
        if not any(isinstance(e, PlannedExercise) for e in self._entries):
            raise InvalidPlanError("Add at least one exercise before starting.")

    def to_json(self) -> list:
        """The plan in the workout plan JSON format, ready to hand to a workout session."""
        items = []
        for entry in self._entries:
            if isinstance(entry, PlannedRest):
                items.append({"name": REST_PERIOD_NAME, "duration": entry.duration})
            else:
                items.append({"name": entry.name, "reps": entry.reps})
        return items

    @classmethod
    def from_json(cls, plan: list, exercise_ids: Iterable[str]) -> "WorkoutPlan":
        """Build a plan from decoded workout plan JSON (the inverse of to_json).

        Raises:
            InvalidPlanError: If the JSON is malformed or names an exercise not in exercise_ids.
        """
        if not isinstance(plan, list):
            raise InvalidPlanError("Plan must be a list of exercises.")
        return cls(exercise_ids, (_parse_entry(i, item) for i, item in enumerate(plan, start=1)))

    def _check_index(self, index: int) -> None:
        if not 0 <= index < len(self._entries):
            raise InvalidPlanError("No such item in the plan.")

def load_plan_file(path: str | Path, exercise_ids: Iterable[str]) -> WorkoutPlan:
    """Read a workout plan JSON file.

    Raises:
        InvalidPlanError: If the file can't be read, isn't JSON, or is not a valid plan.
    """
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as e:
        raise InvalidPlanError(f"Can't read {path}: {e.strerror}.") from e
    except json.JSONDecodeError as e:
        raise InvalidPlanError(f"{path} is not valid JSON: {e.msg} (line {e.lineno}).") from e
    return WorkoutPlan.from_json(data, exercise_ids)

def load_default_plan(exercise_ids: Iterable[str]) -> WorkoutPlan:
    """The hardcoded default workout, for when the user doesn't plan their own.

    Raises:
        InvalidPlanError: If data/workout_plan.json is missing or not valid.
    """
    return load_plan_file(DEFAULT_PLAN_PATH, exercise_ids)

def _parse_entry(index: int, item) -> PlanEntry:
    # only checks the JSON shape; WorkoutPlan checks the values when the entry is added
    where = f"Item {index}"
    if not isinstance(item, dict):
        raise InvalidPlanError(f"{where} must be an object.")
    name = item.get("name")
    if not isinstance(name, str) or not name:
        raise InvalidPlanError(f'{where} needs a "name".')
    where = f"{where} ({name})"

    if name == REST_PERIOD_NAME:
        _check_keys(where, item, REST_KEYS, REST_KEYS)
        return PlannedRest(item["duration"])
    _check_keys(where, item, EXERCISE_KEYS, EXERCISE_KEYS)
    return PlannedExercise(name, item["reps"])

def _check_keys(where: str, item: dict, required: set[str], allowed: set[str]) -> None:
    missing = required - item.keys()
    if missing:
        raise InvalidPlanError(f"{where} is missing {', '.join(sorted(missing))}.")
    unknown = item.keys() - allowed
    if unknown:
        raise InvalidPlanError(f"{where} has unknown field(s) {', '.join(sorted(unknown))}.")

def _check_count(label: str, value) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise InvalidPlanError(f"{label} must be a whole number, 1 or more.")
