import random

class DummyWeightReader:
    """Stand-in for Tuttle's OCR weight reader, for testing without a camera.

    The real reader only has to produce the same thing: a weight, or None if it can't read one,
    which then goes to WorkoutSession.set_weight().
    """

    def __init__(self, weights=(5, 10, 15, 20, 25), rng: random.Random | None = None):
        """
        Args:
            weights: Weights to pick from at random.
            rng: Random source; pass random.Random(seed) for repeatable results.
        """
        self._weights = tuple(weights)
        self._rng = rng or random.Random()

    def read_weight(self) -> float | None:
        return self._rng.choice(self._weights)

class DummyRepDetector:
    """Stand-in for Tuttle's OpenCV rep detection, for testing without a camera.

    Each call "detects" one rep immediately. The real detector processes camera frames and,
    whenever a rep finishes, calls WorkoutSession.record_rep(full_range=...).
    """

    def __init__(self, full_range_chance: float = 0.8, rng: random.Random | None = None):
        """
        Args:
            full_range_chance: Probability, 0 to 1, that a rep is full range.
            rng: Random source; pass random.Random(seed) for repeatable results.
        """
        self._chance = full_range_chance
        self._rng = rng or random.Random()

    def next_rep(self) -> bool:
        """True for a full-range rep, False for a partial one."""
        return self._rng.random() < self._chance
