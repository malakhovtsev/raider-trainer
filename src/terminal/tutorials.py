from pathlib import Path

from formats import resource_root

TUTORIALS_DIR = resource_root(__file__, 2) / "docs" / "images" / "exercises-tutorial"

# exercise id -> picture showing how to do it
TUTORIAL_IMAGES = {
    "pushup": TUTORIALS_DIR / "pushup.png",
    "biceps_curl": TUTORIALS_DIR / "bicep_curl.png",
    "lateral_raise": TUTORIALS_DIR / "lateral_raise.png"
}

def tutorial_image(exercise_id: str) -> Path | None:
    """The tutorial picture for an exercise, or None if there isn't one."""
    path = TUTORIAL_IMAGES.get(exercise_id)
    return path if path is not None and path.exists() else None
