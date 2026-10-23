import time
from collections.abc import Callable

from formats import is_number
from planning import PlanEntry, PlannedExercise, PlannedRest, WorkoutPlan
from workouts import Entry, ExerciseResult, RestPeriod, to_report
from .state import SessionState, SessionStateError

class WorkoutSession:
    """Runs a workout plan, one item at a time, and produces the performance report. This is the class a front end uses.

    It never waits or blocks: the front end (or Tuttle's OCR and OpenCV code) feeds it events,
    so it works from a Qt timer, a terminal loop or a test alike. Call every method from the
    same thread.
    """

    def __init__(self, plan: WorkoutPlan, clock: Callable[[], float] = time.monotonic):
        """
        Args:
            plan: The plan to run. Copied, so later changes to it don't affect the session.
            clock: Returns the current time in seconds; only replaced in tests.

        Raises:
            InvalidPlanError: If the plan has no exercises (see WorkoutPlan.check_ready).
        """
        plan.check_ready()
        self._entries: tuple[PlanEntry, ...] = plan.entries
        self._clock = clock
        self._started_at = clock()
        self._finished_at: float | None = None
        self._results: list[Entry] = []
        self._index = -1
        self._advance()

    @property
    def state(self) -> SessionState:
        return self._state

    @property
    def entries(self) -> tuple[PlanEntry, ...]:
        """Every plan item, in order."""
        return self._entries

    @property
    def index(self) -> int:
        """0-based position of the current item in entries; len(entries) once finished."""
        return self._index

    @property
    def current(self) -> PlanEntry | None:
        """The current exercise or rest, or None once finished."""
        return self._entries[self._index] if self._state != SessionState.FINISHED else None

    @property
    def next_entry(self) -> PlanEntry | None:
        """The item after the current one, for an "Up next" label; None if there's none."""
        return self._entries[self._index + 1] if self._index + 1 < len(self._entries) else None

    @property
    def set_count(self) -> int:
        """How many sets (exercises) the plan has, for "Set 2 of 5"."""
        return sum(isinstance(e, PlannedExercise) for e in self._entries)

    @property
    def set_number(self) -> int:
        """1-based number of the current set; during a rest, of the set just done."""
        return sum(isinstance(e, PlannedExercise) for e in self._entries[:self._index + 1])

    @property
    def elapsed_seconds(self) -> float:
        """Seconds since the session started; stops counting once it's finished."""
        end = self._finished_at if self._finished_at is not None else self._clock()
        return end - self._started_at

    @property
    def weight(self) -> float | None:
        """Weight for the current set, once set_weight() has been called."""
        return self._weight

    @property
    def reps_complete(self) -> int:
        """Full-range reps so far in the current set."""
        return self._reps_complete

    @property
    def reps_failed(self) -> int:
        """Partial reps so far in the current set."""
        return self._reps_failed

    @property
    def reps_left(self) -> int:
        """Full-range reps still planned for the current set, never below 0; 0 when not in a set."""
        if isinstance(self.current, PlannedExercise):
            return max(0, self.current.reps - self._reps_complete)
        return 0

    @property
    def rest_seconds_left(self) -> float:
        """Seconds left in the current rest, never below 0; 0 when not resting."""
        if self._state != SessionState.RESTING:
            return 0
        return max(0.0, self._rest_ends_at - self._clock())

    @property
    def results(self) -> tuple[Entry, ...]:
        """Finished items so far, as performance report entries (ExerciseResult has .performance)."""
        return tuple(self._results)

    def set_weight(self, weight: float | None) -> None:
        """Start the current set with this weight: typed in by the user or read by OCR.

        Args:
            weight: Weight, 0 or more, or None for bodyweight or if it couldn't be read.

        Raises:
            SessionStateError: If not waiting for a weight, or weight is negative.
        """
        self._require(SessionState.WAITING_FOR_WEIGHT, "set the weight")
        if weight is not None and (not is_number(weight) or weight < 0):
            raise SessionStateError("Weight must be a number, 0 or more.")
        self._weight = weight
        self._state = SessionState.IN_SET

    def record_rep(self, full_range: bool) -> None:
        """Count one rep of the current set, as judged by the rep detector.

        A full-range rep counts toward the set's reps; a partial one is recorded as failed.
        The set never ends by itself: reps past the planned number still count, and the user
        moves on with end_set().

        Raises:
            SessionStateError: If not in a set.
        """
        self._require(SessionState.IN_SET, "record a rep")
        if full_range:
            self._reps_complete += 1
        else:
            self._reps_failed += 1

    def end_set(self) -> None:
        """End the current set: the user chose to go on ("Next set"), or skips the exercise.

        The planned reps that weren't done count as failed, so performance reflects them:
        3 of 12 reps done gives 3 complete, 9 failed. Before the weight is set, this skips
        the exercise: 0 complete, all planned reps failed.

        Raises:
            SessionStateError: If the current item is not an exercise.
        """
        if self._state not in (SessionState.WAITING_FOR_WEIGHT, SessionState.IN_SET):
            raise SessionStateError("There's no set to end.")
        self._reps_failed += self.reps_left
        self._finish_set()

    def end_rest(self) -> None:
        """End the current rest: its time is up, or the user skips it.

        Raises:
            SessionStateError: If not resting.
        """
        self._require(SessionState.RESTING, "end a rest")
        self._results.append(RestPeriod(self.current.duration))
        self._advance()

    def skip(self) -> None:
        """Move on to the next item: ends the current set or rest. For a "Skip to next" button.

        Raises:
            SessionStateError: If the session is finished.
        """
        if self._state == SessionState.RESTING:
            self.end_rest()
        elif self._state == SessionState.FINISHED:
            raise SessionStateError("The workout is already finished.")
        else:
            self.end_set()

    def report(self) -> list:
        """The performance report JSON, ready for WorkoutService.save_workout().

        Raises:
            SessionStateError: If the session isn't finished yet.
        """
        self._require(SessionState.FINISHED, "get the report")
        return to_report(tuple(self._results))

    def _finish_set(self) -> None:
        self._results.append(ExerciseResult(
            self.current.name, self._reps_complete, self._reps_failed, self._weight,
        ))
        self._advance()

    def _advance(self) -> None:
        self._index += 1
        self._weight = None
        self._reps_complete = 0
        self._reps_failed = 0
        if self._index >= len(self._entries):
            self._state = SessionState.FINISHED
            self._finished_at = self._clock()
        elif isinstance(self._entries[self._index], PlannedRest):
            self._state = SessionState.RESTING
            self._rest_ends_at = self._clock() + self._entries[self._index].duration
        else:
            self._state = SessionState.WAITING_FOR_WEIGHT

    def _require(self, state: SessionState, action: str) -> None:
        if self._state != state:
            raise SessionStateError(f"Can't {action} now: the session is {self._state.value.replace('_', ' ')}.")
