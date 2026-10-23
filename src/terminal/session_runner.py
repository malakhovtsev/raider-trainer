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

    Weight is typed in or read by the dummy OCR; reps are typed in or simulated by the
    dummy detector. Logged-in users can save the result; guests can't (user is None).
    """

    def __init__(self, plan: WorkoutPlan, workouts: WorkoutService, user: User | None) -> None:
        self._plan = plan
        self._workouts = workouts
        self._user = user
        self._weight_reader = DummyWeightReader()
        self._rep_detector = DummyRepDetector()

    def run(self) -> None:
        self._simulate = ask_yes_no("Simulate reps with the dummy rep detector?")
        while True:
            self._run_session()
            if not ask_yes_no("Begin new session?"):
                return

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
            return
        if choice.startswith("y"):
            text = input("Weight (Enter for none): ").strip()
            try:
                session.set_weight(float(text) if text else None)
            except (ValueError, SessionStateError):
                print("Weight must be a number, 0 or more.")
            return
        # no camera in the terminal, so the dummies get no frame
        weight = self._weight_reader.read_weight(None)
        print(f"OCR read weight: {weight:g}" if weight is not None else "OCR couldn't read a weight.")
        session.set_weight(weight)

    def _do_rep(self, session: WorkoutSession) -> None:
        if self._simulate and session.reps_left > 0:
            # no camera in the terminal, so the dummy detector gets no frame
            reps = self._rep_detector.process(None)
        elif self._simulate:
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
