from pathlib import Path

from formats import (
    DATA_DIR, REST_PERIOD_NAME, check_keys, entry_name, is_number, is_whole_number, read_json_file,
)
from .models import Entry, ExerciseResult, RestPeriod

# hardcoded report, for testing until real reports are sent
SAMPLE_REPORT_PATH = DATA_DIR / "performance_report.json"

EXERCISE_REQUIRED = {"name", "reps_complete", "reps_failed"}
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
    return read_json_file(path, InvalidReportError)

def to_report(entries: tuple[Entry, ...]) -> list:
    """Convert entries back to the report JSON format (the inverse of parse_report)."""
    items = []
    for entry in entries:
        if isinstance(entry, RestPeriod):
            items.append({"name": REST_PERIOD_NAME, "duration": entry.duration})
            continue
        item = {"name": entry.name, "reps_complete": entry.reps_complete,
                "reps_failed": entry.reps_failed}
        if entry.weight is not None:
            item["weight"] = entry.weight
        items.append(item)
    return items

def _parse_entry(index: int, item) -> Entry:
    name, where = entry_name("Exercise", index, item, InvalidReportError)
    if name == REST_PERIOD_NAME:
        check_keys(where, item, REST_KEYS, REST_KEYS, InvalidReportError)
        return RestPeriod(_count(where, item, "duration"))

    check_keys(where, item, EXERCISE_REQUIRED, EXERCISE_ALLOWED, InvalidReportError)
    weight = _weight(where, item["weight"]) if "weight" in item else None
    return ExerciseResult(
        name, _count(where, item, "reps_complete"), _count(where, item, "reps_failed"), weight,
    )

def _count(where: str, item: dict, key: str) -> int:
    value = item[key]
    if not is_whole_number(value) or value < 0:
        raise InvalidReportError(f'{where}: "{key}" must be a whole number, 0 or more.')
    return value

def _weight(where: str, value) -> float:
    if not is_number(value) or value < 0:
        raise InvalidReportError(f'{where}: "weight" must be a number, 0 or more.')
    return value
