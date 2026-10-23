import random
import unittest

from planning import InvalidPlanError, PlannedExercise, PlannedRest, WorkoutPlan
from workouts import ExerciseResult, RestPeriod, parse_report
from session import (
    Difficulty, DummyRepDetector, DummyWeightReader, SessionState, SessionStateError,
    WorkoutSession, feed_frame, workout_advice,
)

LIBRARY = ("pushup", "biceps_curl")

class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now

def make_plan(*entries) -> WorkoutPlan:
    return WorkoutPlan(LIBRARY, entries)

class TestWorkoutSession(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.session = WorkoutSession(make_plan(
            PlannedExercise("pushup", 3),
            PlannedRest(30),
            PlannedExercise("biceps_curl", 2),
        ), clock=self.clock)

    def test_starts_waiting_for_weight_on_first_exercise(self):
        self.assertEqual(self.session.state, SessionState.WAITING_FOR_WEIGHT)
        self.assertEqual(self.session.current, PlannedExercise("pushup", 3))
        self.assertEqual(self.session.index, 0)

    def test_plan_without_exercises_is_rejected(self):
        with self.assertRaises(InvalidPlanError):
            WorkoutSession(make_plan(PlannedRest(30)))

    def test_full_reps_count_down_and_partial_reps_dont(self):
        self.session.set_weight(15)
        self.session.record_rep(full_range=True)
        self.session.record_rep(full_range=False)
        self.assertEqual(self.session.reps_left, 2)
        self.assertEqual((self.session.reps_complete, self.session.reps_failed), (1, 1))

    def test_set_only_ends_when_the_user_moves_on(self):
        self.session.set_weight(15)
        for full in (True, False, True, True, True):
            self.session.record_rep(full)
        # planned 3, did 4: still in the set, extra reps count
        self.assertEqual(self.session.state, SessionState.IN_SET)
        self.assertEqual(self.session.reps_left, 0)
        self.session.end_set()
        self.assertEqual(self.session.state, SessionState.RESTING)
        self.assertEqual(self.session.results, (ExerciseResult("pushup", 4, 1, 15),))

    def test_rest_counts_down_with_the_clock(self):
        self._finish_first_set()
        self.assertEqual(self.session.rest_seconds_left, 30)
        self.clock.now += 12
        self.assertEqual(self.session.rest_seconds_left, 18)
        self.clock.now += 100
        self.assertEqual(self.session.rest_seconds_left, 0)
        self.session.end_rest()
        self.assertEqual(self.session.state, SessionState.WAITING_FOR_WEIGHT)

    def test_full_workout_gives_valid_report(self):
        self._finish_first_set()
        self.session.end_rest()
        self.session.set_weight(None)
        self.session.record_rep(True)
        self.session.record_rep(True)
        self.session.end_set()
        self.assertEqual(self.session.state, SessionState.FINISHED)
        self.assertIsNone(self.session.current)
        report = self.session.report()
        self.assertEqual(report, [
            {"name": "pushup", "reps_complete": 3, "reps_failed": 0, "weight": 15},
            {"name": "rest_period", "duration": 30},
            {"name": "biceps_curl", "reps_complete": 2, "reps_failed": 0},
        ])
        # the report is accepted by the workouts package, so it can be saved
        self.assertEqual(len(parse_report(report)), 3)

    def test_end_set_early_counts_missing_reps_as_failed(self):
        self.session.set_weight(10)
        self.session.record_rep(True)
        self.session.record_rep(False)
        self.session.end_set()
        # 3 planned: 1 full, plus 1 partial and 2 never done
        self.assertEqual(self.session.results, (ExerciseResult("pushup", 1, 3, 10),))
        self.assertEqual(self.session.results[0].performance, 25)
        self.assertEqual(self.session.state, SessionState.RESTING)

    def test_end_set_before_weight_skips_exercise(self):
        self.session.end_set()
        self.assertEqual(self.session.results, (ExerciseResult("pushup", 0, 3),))
        self.assertEqual(self.session.results[0].performance, 0)

    def test_skip_moves_through_sets_and_rests(self):
        self.session.skip()
        self.assertEqual(self.session.state, SessionState.RESTING)
        self.session.skip()
        self.assertEqual(self.session.state, SessionState.WAITING_FOR_WEIGHT)
        self.session.skip()
        self.assertEqual(self.session.state, SessionState.FINISHED)
        self.assertEqual(self.session.results[1], RestPeriod(30))
        with self.assertRaises(SessionStateError):
            self.session.skip()

    def test_actions_in_wrong_state_are_rejected(self):
        for wrong in (lambda: self.session.record_rep(True), self.session.end_rest,
                      self.session.report):
            with self.assertRaises(SessionStateError):
                wrong()
        self.session.set_weight(5)
        with self.assertRaises(SessionStateError):
            self.session.set_weight(5)

    def test_bad_weight_is_rejected(self):
        for bad in (-1, "15", True):
            with self.subTest(bad), self.assertRaises(SessionStateError):
                self.session.set_weight(bad)
        self.assertEqual(self.session.state, SessionState.WAITING_FOR_WEIGHT)

    def test_later_plan_changes_dont_affect_session(self):
        plan = make_plan(PlannedExercise("pushup", 3))
        session = WorkoutSession(plan)
        plan.add_exercise("biceps_curl", 5)
        self.assertEqual(len(session.entries), 1)

    def test_live_info_for_the_workout_screen(self):
        self.assertEqual((self.session.set_number, self.session.set_count), (1, 2))
        self.assertEqual(self.session.next_entry, PlannedRest(30))
        self._finish_first_set()
        self.assertEqual(self.session.set_number, 1)  # resting after set 1
        self.session.end_rest()
        self.assertEqual(self.session.set_number, 2)
        self.assertIsNone(self.session.next_entry)

    def test_elapsed_time_stops_when_finished(self):
        self.clock.now += 50
        self.assertEqual(self.session.elapsed_seconds, 50)
        for _ in range(3):
            self.session.skip()
        self.clock.now += 100
        self.assertEqual(self.session.elapsed_seconds, 50)

    def _finish_first_set(self):
        self.session.set_weight(15)
        for _ in range(3):
            self.session.record_rep(True)
        self.session.end_set()

class FixedDetector:
    """A RepDetector that returns the given reps for every frame."""

    def __init__(self, reps):
        self.reps = reps

    def process(self, frame):
        return self.reps

class TestDetectors(unittest.TestCase):
    def setUp(self):
        self.session = WorkoutSession(make_plan(PlannedExercise("pushup", 2), PlannedRest(10)))
        self.session.set_weight(None)

    def test_feed_frame_records_each_rep(self):
        feed_frame(self.session, FixedDetector([False, True]), frame=None)
        self.assertEqual((self.session.reps_complete, self.session.reps_failed), (1, 1))

    def test_feed_frame_keeps_counting_past_the_plan(self):
        feed_frame(self.session, FixedDetector([True, True, True]), frame=None)
        self.assertEqual(self.session.state, SessionState.IN_SET)
        self.assertEqual(self.session.reps_complete, 3)

    def test_simulated_workout_finishes(self):
        session = WorkoutSession(make_plan(
            PlannedExercise("pushup", 5), PlannedRest(10), PlannedExercise("biceps_curl", 5)))
        reader = DummyWeightReader(rng=random.Random(0))
        detector = DummyRepDetector(rng=random.Random(0))
        while session.state != SessionState.FINISHED:
            if session.state == SessionState.WAITING_FOR_WEIGHT:
                session.set_weight(reader.read_weight(None))
            elif session.state == SessionState.IN_SET:
                feed_frame(session, detector, None)
                if session.reps_left == 0:
                    session.end_set()
            else:
                session.end_rest()
        self.assertEqual([r.reps_complete for r in session.results if isinstance(r, ExerciseResult)],
                         [5, 5])

    def test_dummy_detector_respects_chance(self):
        self.assertEqual(DummyRepDetector(1.0).process(None), [True])
        self.assertEqual(DummyRepDetector(0.0).process(None), [False])

class TestFeedback(unittest.TestCase):
    def test_easy_says_increase_and_hard_says_lower(self):
        self.assertIn("increase", workout_advice(Difficulty.EASY))
        self.assertIn("lighter", workout_advice(Difficulty.HARD))

if __name__ == "__main__":
    unittest.main()
