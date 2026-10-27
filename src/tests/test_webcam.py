import importlib.util
import unittest
from types import SimpleNamespace

HAS_VISION = importlib.util.find_spec("ultralytics") is not None

class FakeTracker:
    """Stands in for a pose tracker: its per-person counts are set by the test."""

    def __init__(self):
        self.states = {}

    def process(self, frame):
        return SimpleNamespace(plot_im=frame)

@unittest.skipUnless(HAS_VISION, "needs the project's .venv with ultralytics")
class TestPoseRepDetector(unittest.TestCase):
    def setUp(self):
        from webcam import PoseRepDetector
        self.detector = object.__new__(PoseRepDetector)  # skip loading the real model
        self.detector._tracker = FakeTracker()
        self.detector._seen = {}
        self.states = self.detector._tracker.states

    def test_reports_each_new_rep_once(self):
        self.states[1] = {"count": 2}
        self.assertEqual(self.detector.process("frame"), [True, True])
        self.assertEqual(self.detector.process("frame"), [])
        self.states[1] = {"count": 3}
        self.assertEqual(self.detector.process("frame"), [True])

    def test_person_found_again_under_a_new_id_keeps_counting(self):
        self.states[1] = {"count": 4}
        self.detector.process("frame")
        self.states[2] = {"count": 1}
        self.assertEqual(self.detector.process("frame"), [True])

    def test_unknown_exercise_is_rejected(self):
        from webcam import PoseRepDetector
        with self.assertRaises(ValueError):
            PoseRepDetector("squat")

if __name__ == "__main__":
    unittest.main()
