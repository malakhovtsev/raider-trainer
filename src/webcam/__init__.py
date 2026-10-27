import os

# must be set before Ultralytics is imported: hides its settings dump and per-frame log lines
os.environ.setdefault("YOLO_VERBOSE", "False")

from .detector import PoseRepDetector
from .trackers import TRACKERS
