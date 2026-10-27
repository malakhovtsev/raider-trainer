from auth import User
from planning import WorkoutPlan
from session import Difficulty, SessionState, SessionStateError, WorkoutSession, workout_advice
from workouts import WorkoutService
from .console import ask_yes_no, wait_for_enter_with_timer
from .formatting import format_result

class SessionRunner:
    """Runs workout sessions in the terminal with the webcam, following the flowchart's session loop.

    Reps are counted by pose tracking; the weight is read by OCR or typed in. Logged-in users
    can save the result; guests can't (user is None).
    """

    def __init__(self, plan: WorkoutPlan, workouts: WorkoutService, user: User | None) -> None:
        self._plan = plan
        self._workouts = workouts
        self._user = user
        self._camera = None
        self._weight_reader = None

    def run(self) -> None:
        if not self._start_camera():
            return
        try:
            while True:
                self._run_session()
                if not ask_yes_no("Begin new session?"):
                    return
        finally:
            self._camera.close()

    def _start_camera(self) -> bool:
        """Open the webcam and load the weight reader; False (with a message) if that's not possible."""
        try:
            # imported here so the rest of the app works without OpenCV and the models
            from webcam.weight_reader import OcrWeightReader
            from .webcam_set import Webcam
        except ImportError as e:
            print(f"Workouts need the project's packages ({e.name} is missing). "
                  "Run the app with ../.venv/bin/python (see the README).")
            return False
        print("Opening the webcam...")
        self._camera = Webcam()
        while not self._camera.opened:
            # the first time, the system asks for camera permission and this attempt fails
            choice = input("Can't open the webcam. If you were just asked for camera permission, allow it "
                           "and press Enter to try again (q = back to the homescreen): ").strip().lower()
            if choice.startswith("q"):
                return False
            self._camera = Webcam()
        print("Loading the weight reader (OCR), this takes a few seconds...")
        self._weight_reader = OcrWeightReader()
        return True

    def _run_session(self) -> None:
        from .webcam_set import run_webcam_set, show_tutorial
        session = WorkoutSession(self._plan)
        while session.state != SessionState.FINISHED:
            if session.state == SessionState.WAITING_FOR_WEIGHT:
                print(f"\nSet {session.set_number} of {session.set_count}: "
                      f"{session.current.name}, {session.current.reps} reps")
                print("Showing how to do it; press space in the window to continue.")
                show_tutorial(session.current.name)
                self._get_weight(session)
            elif session.state == SessionState.IN_SET:
                run_webcam_set(session, self._camera)
            else:
                print()
                wait_for_enter_with_timer(lambda: session.rest_seconds_left, "Rest")
                session.end_rest()
        self._finish(session)

    def _get_weight(self, session: WorkoutSession) -> None:
        choice = input("Enter weight manually? (y/n, s = skip exercise): ").strip().lower()
        if choice.startswith("s"):
            session.end_set()
        elif choice.startswith("y"):
            self._type_weight(session)
        else:
            self._read_weight_from_camera(session)

    def _type_weight(self, session: WorkoutSession) -> None:
        text = input("Weight (Enter for none): ").strip()
        try:
            session.set_weight(float(text) if text else None)
        except (ValueError, SessionStateError):
            print("Weight must be a number, 0 or more.")

    def _read_weight_from_camera(self, session: WorkoutSession) -> None:
        from .webcam_set import scan_weight
        rejected = set()
        while True:
            weight = scan_weight(self._camera, self._weight_reader, rejected)
            if weight is None:
                self._type_weight(session)
                return
            if ask_yes_no(f"Read weight: {weight:g}. Is that correct?"):
                session.set_weight(weight)
                return
            rejected.add(weight)
            print("OK, show it again.")

    def _finish(self, session: WorkoutSession) -> None:
        print("\nYour workout is finished.")
        for result in session.results:
            print(f"    {format_result(result)}")
        print(workout_advice(self._ask_difficulty()))
        if self._user is None:
            print("Log in to save your workouts.")
        elif ask_yes_no("Do you want to save the workout?"):
            workout = self._workouts.save_workout(self._user.username, session.report())
            print(f"Saved workout #{workout.id}.")

    @staticmethod
    def _ask_difficulty() -> Difficulty:
        while True:
            choice = input("Was the workout easy or hard? (e/h): ").strip().lower()
            if choice in ("e", "h"):
                return Difficulty.EASY if choice == "e" else Difficulty.HARD
            print("Invalid choice.")
