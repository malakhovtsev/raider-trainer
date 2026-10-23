from pathlib import Path

from formats import DATA_DIR, REST_PERIOD_NAME, check_keys, entry_name, read_json_file, write_json_file
from .models import InvalidPlanError, PlanEntry, PlannedExercise, PlannedRest

# hardcoded plan, used when the user doesn't plan their own
DEFAULT_PLAN_PATH = DATA_DIR / "workout_plan.json"

EXERCISE_KEYS = {"name", "reps"}
REST_KEYS = {"name", "duration"}

def parse_plan(plan: list) -> tuple[PlanEntry, ...]:
    """Convert decoded workout plan JSON to entries.

    Only checks the shape; WorkoutPlan checks the values when the entries are added.

    Raises:
        InvalidPlanError: If the JSON doesn't have the plan format.
    """
    if not isinstance(plan, list):
        raise InvalidPlanError("Plan must be a list of exercises.")
    return tuple(_parse_entry(i, item) for i, item in enumerate(plan, start=1))

def plan_to_json(entries: tuple[PlanEntry, ...]) -> list:
    """Convert entries to the workout plan JSON format (the inverse of parse_plan)."""
    return [
        {"name": REST_PERIOD_NAME, "duration": e.duration} if isinstance(e, PlannedRest)
        else {"name": e.name, "reps": e.reps}
        for e in entries
    ]

def read_plan_file(path: str | Path) -> list:
    """Read a workout plan JSON file, undecoded into entries.

    Raises:
        InvalidPlanError: If the file can't be read or is not valid JSON.
    """
    return read_json_file(path, InvalidPlanError)

def write_plan_file(path: str | Path, entries: tuple[PlanEntry, ...]) -> None:
    """Write entries to a workout plan JSON file.

    Raises:
        InvalidPlanError: If the file can't be written.
    """
    write_json_file(path, plan_to_json(entries), InvalidPlanError)

def _parse_entry(index: int, item) -> PlanEntry:
    name, where = entry_name("Item", index, item, InvalidPlanError)
    if name == REST_PERIOD_NAME:
        check_keys(where, item, REST_KEYS, REST_KEYS, InvalidPlanError)
        return PlannedRest(item["duration"])
    check_keys(where, item, EXERCISE_KEYS, EXERCISE_KEYS, InvalidPlanError)
    return PlannedExercise(name, item["reps"])
