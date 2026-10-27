from typing import Any, Protocol

from .session import WorkoutSession

Frame = Any
"""A camera frame (an OpenCV image)."""

class RepDetector(Protocol):
    """Counts reps from camera frames, e.g. webcam.PoseRepDetector. Make a new one for each set."""

    def process(self, frame: Frame) -> list[bool]:
        """Look at one frame; return the reps that finished in it, usually none.

        Each rep is True for a full range of motion, False for a partial one.
        """

class WeightReader(Protocol):
    """Reads the weight from a camera frame, e.g. webcam.OcrWeightReader."""

    def read_weight(self, frame: Frame) -> float | None:
        """Read the weight visible in the frame, or None if it can't."""

def feed_frame(session: WorkoutSession, detector: RepDetector, frame: Frame) -> None:
    """Pass one frame to the detector and record the reps it saw. Call it for every camera frame during a set."""
    for full_range in detector.process(frame):
        session.record_rep(full_range)
