from pathlib import Path

from ultralytics.solutions import ai_gym as gym

from pose_track.exercises import TrackPushup

# the pose model at the repo root; an absolute path so it works from any folder
MODEL_PATH = str(Path(__file__).parents[2] / "yolo26n-pose.pt")

class TrackBicepsCurl(TrackPushup):
    """Tuttle's push-up tracker with biceps-curl angles: arm straight above 145°, curled below 60°."""

    def __init__(self, model: str = MODEL_PATH):
        gym.AIGym.__init__(
            self, model=model, kpts=[6, 8, 10], up_angle=145.0, down_angle=60.0, show_labels=True,
        )

# exercise id -> tracker class; add an entry to track another exercise
TRACKERS = {
    "pushup": TrackPushup,
    "biceps_curl": TrackBicepsCurl,
}
