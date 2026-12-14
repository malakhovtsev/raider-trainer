"""Building blocks shared by the app's JSON formats: workout plans and performance reports."""
import json
import sys
from pathlib import Path

def resource_root(file: str, dev_levels: int) -> Path:
    """The folder bundled resources (data/, style/, docs/images/, the pose model) live in.

    In a normal run this is `dev_levels` directories above `file`, i.e. the repo root.
    In a PyInstaller build, bundled code and bundled data files end up in sibling
    folders on macOS (an app bundle's Contents/Frameworks vs Contents/Resources)
    instead of together, so frozen mode is resolved separately from dev mode.
    """
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
        return base.parent / "Resources" if sys.platform == "darwin" else base
    return Path(file).resolve().parents[dev_levels]

DATA_DIR = resource_root(__file__, 1) / "data"
REST_PERIOD_NAME = "rest_period"

def read_json_file(path: str | Path, error: type[Exception]):
    """Read and decode a JSON file, raising `error` with display-ready text if that fails."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except OSError as e:
        raise error(f"Can't read {path}: {e.strerror}.") from e
    except json.JSONDecodeError as e:
        raise error(f"{path} is not valid JSON: {e.msg} (line {e.lineno}).") from e

def write_json_file(path: str | Path, data, error: type[Exception]) -> None:
    """Write data as indented JSON, raising `error` with display-ready text if that fails."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
            f.write("\n")
    except OSError as e:
        raise error(f"Can't write {path}: {e.strerror}.") from e

def entry_name(label: str, index: int, item, error: type[Exception]) -> tuple[str, str]:
    """Check one list item is an object with a "name"; return the name and a "where" label for messages."""
    where = f"{label} {index}"
    if not isinstance(item, dict):
        raise error(f"{where} must be an object.")
    name = item.get("name")
    if not isinstance(name, str) or not name:
        raise error(f'{where} needs a "name".')
    return name, f"{where} ({name})"

def check_keys(where: str, item: dict, required: set[str], allowed: set[str],
               error: type[Exception]) -> None:
    """Raise `error` if item is missing a required key or has one that isn't allowed."""
    missing = required - item.keys()
    if missing:
        raise error(f"{where} is missing {', '.join(sorted(missing))}.")
    unknown = item.keys() - allowed
    if unknown:
        raise error(f"{where} has unknown field(s) {', '.join(sorted(unknown))}.")

def is_whole_number(value) -> bool:
    # bool is a subclass of int, so exclude it explicitly
    return isinstance(value, int) and not isinstance(value, bool)

def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)
