import json
from pathlib import Path

from .models import REST_PERIOD_NAME, Entry, ExerciseResult, RestPeriod

# hardcoded report in the repo-level data/ folder, for testing until real reports are sent
SAMPLE_REPORT_PATH = Path(__file__).parents[3] / "data" / "performance_report.json"

EXERCISE_REQUIRED = {"name", "reps_complete", "reps_failed", "performance"}
EXERCISE_ALLOWED = EXERCISE_REQUIRED | {"weight"}
REST_KEYS = {"name", "duration"}

class InvalidReportError(ValueError):
    """The performance report is not valid. str(error) is ready-to-display English text."""

def parse_report(report: list) -> tuple[Entry, ...]:
    """Validate a performance report and convert it to entries.

    Args:
        report: Decoded JSON: a list of exercises and rest periods.

    Raises:
        InvalidReportError: If the report is malformed.
    """
    if not isinstance(report, list):
        raise InvalidReportError("Report must be a list of exercises.")
    if not report:
        raise InvalidReportError("Report has no exercises.")
    return tuple(_parse_entry(i, item) for i, item in enumerate(report, start=1))

def load_report_file(path: str | Path) -> list:
    """Read a performance report JSON file.

    Raises:
        InvalidReportError: If the file can't be read or is not valid JSON.
    """
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except OSError as e:
        raise InvalidReportError(f"Can't read {path}: {e.strerror}.") from e
    except json.JSONDecodeError as e:
        raise InvalidReportError(f"{path} is not valid JSON: {e.msg} (line {e.lineno}).") from e

def to_report(entries: tuple[Entry, ...]) -> list:
    """Convert entries back to the report JSON format (the inverse of parse_report)."""
    exercises = []
    for entry in entries:
        if isinstance(entry, RestPeriod):
            exercises.append({"name": REST_PERIOD_NAME, "duration": entry.duration})
        else:
            item = {
                "name": entry.name,
                "reps_complete": entry.reps_complete,
                "reps_failed": entry.reps_failed,
                "performance": entry.performance,
            }
            if entry.weight is not None:
                item["weight"] = entry.weight
            exercises.append(item)
    return exercises

def _parse_entry(index: int, item) -> Entry:
    where = f"Exercise {index}"
    if not isinstance(item, dict):
        raise InvalidReportError(f"{where} must be an object.")
    name = item.get("name")
    if not isinstance(name, str) or not name:
        raise InvalidReportError(f'{where} needs a "name".')
    where = f"{where} ({name})"

    if name == REST_PERIOD_NAME:
        _check_keys(where, item, REST_KEYS, REST_KEYS)
        return RestPeriod(_count(where, item, "duration"))

    _check_keys(where, item, EXERCISE_REQUIRED, EXERCISE_ALLOWED)
    performance = _number(where, item, "performance")
    if performance > 100:
        raise InvalidReportError(f'{where}: "performance" must be between 0 and 100.')
    weight = _number(where, item, "weight") if "weight" in item else None
    return ExerciseResult(
        name,
        _count(where, item, "reps_complete"),
        _count(where, item, "reps_failed"),
        performance,
        weight,
    )

def _check_keys(where: str, item: dict, required: set[str], allowed: set[str]) -> None:
    missing = required - item.keys()
    if missing:
        raise InvalidReportError(f"{where} is missing {', '.join(sorted(missing))}.")
    unknown = item.keys() - allowed
    if unknown:
        raise InvalidReportError(f"{where} has unknown field(s) {', '.join(sorted(unknown))}.")

def _count(where: str, item: dict, key: str) -> int:
    value = item[key]
    # bool is a subclass of int, so exclude it explicitly
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise InvalidReportError(f'{where}: "{key}" must be a whole number, 0 or more.')
    return value

def _number(where: str, item: dict, key: str) -> float:
    value = item[key]
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
        raise InvalidReportError(f'{where}: "{key}" must be a number, 0 or more.')
    return value
