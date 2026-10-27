from .trackers import MODEL_PATH, TRACKERS

class PoseRepDetector:
    """A session RepDetector backed by Tuttle's pose trackers. Make a new one for each set.

    Every rep the tracker counts is a full-range rep: the tracker can't detect partial ones yet.
    """

    def __init__(self, exercise_id: str):
        """
        Raises:
            ValueError: If there's no tracker for this exercise.
        """
        if exercise_id not in TRACKERS:
            raise ValueError(f'There is no pose tracker for "{exercise_id}".')
        self._tracker = TRACKERS[exercise_id](model=MODEL_PATH)
        self._seen: dict[int, int] = {}
        self.annotated_frame = None
        """The last frame with the skeleton and angle drawn on it, for display."""

    def process(self, frame) -> list[bool]:
        self.annotated_frame = self._tracker.process(frame).plot_im
        # counts are kept per tracked person id; a new id appears if the person is lost
        # and found again, so add up the increases across all ids
        new_reps = 0
        for track_id, state in self._tracker.states.items():
            new_reps += max(0, state["count"] - self._seen.get(track_id, 0))
            self._seen[track_id] = state["count"]
        return [True] * new_reps
