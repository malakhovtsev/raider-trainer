from pathlib import Path

from ultralytics.solutions import ai_gym as gym

from pose_track.exercises import TrackPushup, TrackBicepsCurl, TrackLatRaise

# the pose model at the repo root; an absolute path so it works from any folder
MODEL_PATH = str(Path(__file__).parents[2] / "yolo26n-pose.pt")

# exercise id -> tracker class; add an entry to track another exercise
TRACKERS = {
    "pushup": TrackPushup,
    "biceps_curl": TrackBicepsCurl,
    "lateral_raise": TrackLatRaise
}
