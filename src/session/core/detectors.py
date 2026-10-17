import random
from typing import Any, Protocol

from .session import WorkoutSession
from .state import SessionState

Frame = Any
"""A camera frame (an OpenCV image). The dummies ignore it, so the terminal passes None."""

class RepDetector(Protocol):
    """What Tuttle's OpenCV rep detection provides. Make a new one for each set."""

    def process(self, frame: Frame) -> list[bool]:
        """Look at one frame; return the reps that finished in it, usually none.

        Each rep is True for a full range of motion, False for a partial one.
        """

class WeightReader(Protocol):
    """What Tuttle's OCR provides."""

    def read_weight(self, frame: Frame) -> float | None:
        """Read the weight visible in the frame, or None if it can't."""

def feed_frame(session: WorkoutSession, detector: RepDetector, frame: Frame) -> None:
    """Pass one frame to the detector and record the reps it saw. Call it for every camera frame during a set."""
    for full_range in detector.process(frame):
        # the set may end on a rep from this frame; ignore any reps after that
        if session.state != SessionState.IN_SET:
            return
        session.record_rep(full_range)

class DummyRepDetector:
    """Stand-in RepDetector for testing without a camera: every frame "finishes" one rep."""

    def __init__(self, full_range_chance: float = 0.8, rng: random.Random | None = None):
        """
        Args:
            full_range_chance: Probability, 0 to 1, that a rep is full range.
            rng: Random source; pass random.Random(seed) for repeatable results.
        """
        self._chance = full_range_chance
        self._rng = rng or random.Random()

    def process(self, frame: Frame) -> list[bool]:
        return [self._rng.random() < self._chance]

class DummyWeightReader:
    """Stand-in WeightReader for testing without a camera: picks a random weight."""

    def __init__(self, weights=(5, 10, 15, 20, 25), rng: random.Random | None = None):
        """
        Args:
            weights: Weights to pick from at random.
            rng: Random source; pass random.Random(seed) for repeatable results.
        """
        self._weights = tuple(weights)
        self._rng = rng or random.Random()

    def read_weight(self, frame: Frame) -> float | None:
        return self._rng.choice(self._weights)
