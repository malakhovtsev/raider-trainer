import cv2

from session import SessionState, WorkoutSession
from webcam import PoseRepDetector

WINDOW = "RaiderTrainer"

class Webcam:
    """The camera, opened once per workout."""

    def __init__(self, index: int = 0) -> None:
        self._capture = cv2.VideoCapture(index)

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

def grab_weight_frame(camera: Webcam):
    """Show the camera until the user presses space (returns that frame) or t (returns None, to type)."""
    print("Hold the weight's number up to the camera and press space in the camera window "
          "(t to type it instead).")
    try:
        while True:
            frame = camera.read()
            if frame is None:
                print("Can't read from the webcam.")
                return None
            image = frame.copy()
            _draw_text(image, "Show the weight's number: space = read it, t = type it")
            cv2.imshow(WINDOW, image)
            key = cv2.waitKey(1) & 0xFF
            if key == ord(" "):
                return frame
            if key == ord("t"):
                return None
    finally:
        cv2.destroyWindow(WINDOW)
        cv2.waitKey(1)

def run_webcam_set(session: WorkoutSession, camera: Webcam) -> None:
    """Show the camera with pose tracking and count reps until the user presses n in the window."""
    detector = PoseRepDetector(session.current.name)
    print("Do your reps in front of the camera. Press n in the camera window for the next set.")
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
        _draw_status(image, session)
        cv2.imshow(WINDOW, image)
        if cv2.waitKey(1) & 0xFF == ord("n"):
            session.end_set()
    cv2.destroyWindow(WINDOW)
    cv2.waitKey(1)

def _draw_status(image, session: WorkoutSession) -> None:
    exercise = session.current
    _draw_text(image, f"{exercise.name}: {session.reps_complete}/{exercise.reps} reps   n = next set")

def _draw_text(image, text: str) -> None:
    # white text with a black outline, readable on any background
    cv2.putText(image, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 5, cv2.LINE_AA)
    cv2.putText(image, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
