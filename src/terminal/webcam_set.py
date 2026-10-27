import threading
import time

import cv2
import numpy as np

from session import SessionState, WorkoutSession
from webcam import PoseRepDetector
from .tutorials import tutorial_image

WINDOW = "RaiderTrainer"
COUNTDOWN_SECONDS = 3

class Webcam:
    """The camera, opened once per workout. Press c in the window to switch to the next one."""

    _index = 0  # the camera chosen last, so it's used again until the app closes

    def __init__(self) -> None:
        self._capture = cv2.VideoCapture(Webcam._index)
        if not self._capture.isOpened() and Webcam._index != 0:
            self._use_first_camera()  # the chosen camera was unplugged

    def next_camera(self) -> None:
        """Switch to the next camera, or back to the first after the last one."""
        self._capture.release()
        Webcam._index += 1
        self._capture = cv2.VideoCapture(Webcam._index)
        if not self._capture.isOpened():
            self._use_first_camera()
        print(f"Using camera {Webcam._index}.")

    def _use_first_camera(self) -> None:
        Webcam._index = 0
        self._capture = cv2.VideoCapture(0)

    @property
    def opened(self) -> bool:
        return self._capture.isOpened()

    def read(self):
        """The next frame, or None if the camera can't deliver one."""
        ok, frame = self._capture.read()
        return frame if ok else None

    def close(self) -> None:
        self._capture.release()
        cv2.destroyAllWindows()
        cv2.waitKey(1)  # lets the window actually close on macOS

def show_tutorial(exercise_id: str) -> None:
    """Show the exercise's tutorial picture until the user presses space."""
    path = tutorial_image(exercise_id)
    image = cv2.imread(str(path)) if path else None
    if image is None:
        return
    _draw_text(image, f"How to do it: {exercise_id}   space = continue", dark=True)
    cv2.imshow(WINDOW, image)
    while cv2.waitKey(50) & 0xFF != ord(" "):
        pass
    _close_window()

def scan_weight(camera: Webcam, reader, rejected: set) -> float | None:
    """Look for a weight number in the camera until one is read twice in a row.

    The camera keeps running smoothly while a background thread reads text from the latest
    frame; boxes are drawn around what it finds. Numbers in `rejected` are skipped.
    Returns None if the user presses t to type the weight instead.
    """
    print("Hold the weight's number up to the camera (t in the camera window to type it instead).")
    ocr = _BackgroundOcr(reader)
    try:
        while True:
            frame = camera.read()
            if frame is None:
                print("Can't read from the webcam.")
                return None
            ocr.give(frame)
            weight = ocr.confirmed_weight(rejected)
            if weight is not None:
                return weight
            image = frame.copy()
            _draw_readings(image, ocr.readings)
            _draw_text(image, "Show the weight's number   t = type it   c = next camera")
            cv2.imshow(WINDOW, image)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("t"):
                return None
            if key == ord("c"):
                camera.next_camera()
    finally:
        ocr.stop()
        _close_window()

class _BackgroundOcr:
    """Reads text from the newest camera frame on its own thread, so the window never freezes."""

    def __init__(self, reader) -> None:
        self._reader = reader
        self._frame = None
        self._lock = threading.Lock()
        self._stopped = threading.Event()
        self.readings = []
        """Text found in the most recent read, for drawing boxes."""
        self._weights = []  # the weight from each read, newest last
        threading.Thread(target=self._run, daemon=True).start()

    def give(self, frame) -> None:
        with self._lock:
            self._frame = frame

    def confirmed_weight(self, rejected: set) -> float | None:
        """A weight read in the last two reads in a row, not rejected; None until then."""
        if len(self._weights) >= 2 and self._weights[-1] == self._weights[-2]:
            weight = self._weights[-1]
            if weight is not None and weight not in rejected:
                return weight
        return None

    def stop(self) -> None:
        self._stopped.set()

    def _run(self) -> None:
        while not self._stopped.is_set():
            with self._lock:
                frame, self._frame = self._frame, None
            if frame is None:
                time.sleep(0.01)
                continue
            self.readings = self._reader.read_text(frame)
            weights = [r for r in self.readings if r.weight is not None]
            weight = max(weights, key=lambda r: r.confidence).weight if weights else None
            self._weights = (self._weights + [weight])[-2:]

def _draw_readings(image, readings) -> None:
    # green box and value around numbers, thin gray box around other text
    for reading in readings:
        points = np.array(reading.box, dtype=np.int32)
        if reading.weight is None:
            cv2.polylines(image, [points], True, (160, 160, 160), 1)
            continue
        cv2.polylines(image, [points], True, (0, 220, 0), 3)
        x, y = points.min(axis=0)
        cv2.putText(image, f"{reading.weight:g}", (int(x), max(20, int(y) - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 220, 0), 2, cv2.LINE_AA)

def run_webcam_set(session: WorkoutSession, camera: Webcam) -> None:
    """Get ready, count down, then count reps until the user presses n in the window."""
    detector = PoseRepDetector(session.current.name)
    print("Get in position in front of the camera and press space in the camera window to start.")
    if not _get_ready(session, camera, detector):
        return
    print("Go! Press n in the camera window for the next set.")
    while session.state == SessionState.IN_SET:
        frame = camera.read()
        if frame is None:
            print("Can't read from the webcam; ending the set.")
            session.end_set()
            break
        for full in detector.process(frame):
            session.record_rep(full)
            print(f"  rep counted, {session.reps_left} left" if session.reps_left
                  else "  rep counted, planned reps done")
        image = detector.annotated_frame
        exercise = session.current
        _draw_text(image, f"{exercise.name}: {session.reps_complete}/{exercise.reps} reps   n = next set")
        cv2.imshow(WINDOW, image)
        if cv2.waitKey(1) & 0xFF == ord("n"):
            session.end_set()
    _close_window()

def _get_ready(session: WorkoutSession, camera: Webcam, detector: PoseRepDetector) -> bool:
    """Show the tracked pose until space, then a countdown. Reps seen meanwhile don't count.

    Returns False if the camera stopped (the set is ended then).
    """
    countdown_ends = None
    while countdown_ends is None or time.monotonic() < countdown_ends:
        frame = camera.read()
        if frame is None:
            print("Can't read from the webcam; ending the set.")
            session.end_set()
            _close_window()
            return False
        detector.process(frame)  # keeps tracking so the skeleton shows; these reps are dropped
        image = detector.annotated_frame
        if countdown_ends is None:
            _draw_text(image, "Get in position   space = start   c = next camera")
        else:
            _draw_text(image, f"Starting in {int(countdown_ends - time.monotonic()) + 1}...")
        cv2.imshow(WINDOW, image)
        key = cv2.waitKey(1) & 0xFF
        if key == ord(" ") and countdown_ends is None:
            countdown_ends = time.monotonic() + COUNTDOWN_SECONDS
        elif key == ord("c") and countdown_ends is None:
            camera.next_camera()
    return True

def _close_window() -> None:
    cv2.destroyWindow(WINDOW)
    cv2.waitKey(1)  # lets the window actually close on macOS

def _draw_text(image, text: str, dark: bool = False) -> None:
    # outlined so it's readable on the camera picture; dark=True for black text on light images
    fill, outline = ((0, 0, 0), (255, 255, 255)) if dark else ((255, 255, 255), (0, 0, 0))
    cv2.putText(image, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, outline, 5, cv2.LINE_AA)
    cv2.putText(image, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, fill, 2, cv2.LINE_AA)
