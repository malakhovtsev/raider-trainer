from auth import User
from planning import WorkoutPlan
from session import (
    Difficulty, DummyRepDetector, DummyWeightReader, SessionState, SessionStateError,
    WorkoutSession, workout_advice,
)
from workouts import WorkoutService
from .console import ask_yes_no, wait_for_enter_with_timer
from .formatting import format_result

class SessionRunner:
    """Runs workout sessions in the terminal, following the flowchart's session loop.

    Weight is typed in or read by the dummy OCR. Reps come from the webcam with pose tracking,
    the dummy detector, or are typed in. Logged-in users can save the result; guests can't
    (user is None).
    """

    def __init__(self, plan: WorkoutPlan, workouts: WorkoutService, user: User | None) -> None:
        self._plan = plan
        self._workouts = workouts
        self._user = user
        self._weight_reader = DummyWeightReader()
        self._rep_detector = DummyRepDetector()

    def run(self) -> None:
        self._mode = self._choose_rep_source()
        try:
            while True:
                self._run_session()
                if not ask_yes_no("Begin new session?"):
                    return
        finally:
            if self._camera is not None:
                self._camera.close()

    def _choose_rep_source(self) -> str:
        self._camera = None
        choice = input("Reps from: w = webcam, s = simulated, t = typed: ").strip().lower()
        if choice.startswith("s"):
            return "simulated"
        if not choice.startswith("w"):
            return "typed"
        try:
            # imported here so the other modes work without OpenCV and the pose model
            from .webcam_set import Webcam
        except ImportError as e:
            print(f"Webcam mode needs the project's packages ({e.name} is missing); typing reps instead.")
            return "typed"
        print("Opening the webcam...")
        self._camera = Webcam()
        if not self._camera.opened:
            print("Can't open the webcam (check the camera permission); typing reps instead.")
            self._camera = None
            return "typed"
        self._load_ocr()
        return "webcam"

    def _load_ocr(self) -> None:
        try:
            from webcam.weight_reader import OcrWeightReader
        except ImportError:
            print("EasyOCR isn't installed; the weight will come from the dummy OCR.")
            return
        print("Loading the weight reader (OCR), this takes a few seconds...")
        self._weight_reader = OcrWeightReader()

    def _run_session(self) -> None:
        session = WorkoutSession(self._plan)
        while session.state != SessionState.FINISHED:
            if session.state == SessionState.WAITING_FOR_WEIGHT:
                print(f"\nSet {session.set_number} of {session.set_count}: "
                      f"{session.current.name}, {session.current.reps} reps")
                self._get_weight(session)
            elif session.state == SessionState.IN_SET:
                self._do_rep(session)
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
        elif self._mode == "webcam":
            self._read_weight_from_camera(session)
        else:
            # no camera in these modes, so the dummy OCR gets no frame
            weight = self._weight_reader.read_weight(None)
            print(f"OCR read weight: {weight:g}" if weight is not None else "OCR couldn't read a weight.")
            session.set_weight(weight)

    def _type_weight(self, session: WorkoutSession) -> None:
        text = input("Weight (Enter for none): ").strip()
        try:
            session.set_weight(float(text) if text else None)
        except (ValueError, SessionStateError):
            print("Weight must be a number, 0 or more.")

    def _read_weight_from_camera(self, session: WorkoutSession) -> None:
        from .webcam_set import grab_weight_frame
        while True:
            frame = grab_weight_frame(self._camera)
            if frame is None:
                self._type_weight(session)
                return
            print("Reading the number...")
            weight = self._weight_reader.read_weight(frame)
            if weight is None:
                print("Couldn't find a number. Try again: hold it closer, facing the camera, in good light.")
            elif ask_yes_no(f"Read weight: {weight:g}. Is that correct?"):
                session.set_weight(weight)
                return
            else:
                print("Let's try again.")

    def _do_rep(self, session: WorkoutSession) -> None:
        if self._mode == "webcam":
            from .webcam_set import run_webcam_set
            run_webcam_set(session, self._camera)
            return
        if self._mode == "simulated" and session.reps_left > 0:
            # no camera in the terminal, so the dummy detector gets no frame
            reps = self._rep_detector.process(None)
        elif self._mode == "simulated":
            # the user, not the session, decides when the set is over
            input("Planned reps done. Press Enter for the next set. ")
            session.end_set()
            return
        else:
            choice = input("Rep (f = full, p = partial, n = next set): ").strip().lower()
            if choice.startswith("n"):
                session.end_set()
                return
            if choice not in ("f", "p"):
                print("Invalid choice.")
                return
            reps = [choice == "f"]
        for full in reps:
            session.record_rep(full)
            left = f"{session.reps_left} left" if session.reps_left else "planned reps done"
            print(f"  {'full' if full else 'partial'} rep, {left}")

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
