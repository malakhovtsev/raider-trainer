import json
import tempfile
import unittest
from pathlib import Path

from planning import (
    DEFAULT_PLAN_PATH, InvalidPlanError, PlannedExercise, PlannedRest, WorkoutPlan,
    load_default_plan, load_plan_file, save_plan_file,
)

LIBRARY = ("pushup", "biceps_curl", "db_press")

class TestBuildingPlan(unittest.TestCase):
    def setUp(self):
        self.plan = WorkoutPlan(LIBRARY)

    def test_new_plan_is_empty(self):
        self.assertEqual(self.plan.entries, ())

    def test_add_exercises_and_rests_in_order(self):
        self.plan.add_exercise("pushup", 10)
        self.plan.add_rest(30)
        self.plan.add_exercise("biceps_curl", 12)
        self.assertEqual(self.plan.entries, (
            PlannedExercise("pushup", 10),
            PlannedRest(30),
            PlannedExercise("biceps_curl", 12),
        ))

    def test_exercise_must_be_in_library(self):
        with self.assertRaisesRegex(InvalidPlanError, "squat"):
            self.plan.add_exercise("squat", 10)

    def test_bad_values_are_rejected(self):
        for bad in (lambda: self.plan.add_exercise("pushup", 0),
                    lambda: self.plan.add_exercise("pushup", 2.5),
                    lambda: self.plan.add_exercise("pushup", True),
                    lambda: self.plan.add_rest(0)):
            with self.assertRaises(InvalidPlanError):
                bad()
        self.assertEqual(self.plan.entries, ())

    def test_remove(self):
        self.plan.add_exercise("pushup", 10)
        self.plan.add_rest(30)
        self.plan.remove(0)
        self.assertEqual(self.plan.entries, (PlannedRest(30),))

    def test_move(self):
        self.plan.add_exercise("pushup", 10)
        self.plan.add_rest(30)
        self.plan.add_exercise("db_press", 8)
        self.plan.move(2, 0)
        self.assertEqual([getattr(e, "name", "rest") for e in self.plan.entries],
                         ["db_press", "pushup", "rest"])

    def test_bad_index_is_rejected(self):
        self.plan.add_exercise("pushup", 10)
        for bad in (lambda: self.plan.remove(1), lambda: self.plan.remove(-1),
                    lambda: self.plan.move(0, 5)):
            with self.assertRaises(InvalidPlanError):
                bad()

    def test_ready_needs_an_exercise(self):
        with self.assertRaises(InvalidPlanError):
            self.plan.check_ready()
        self.plan.add_exercise("pushup", 10)
        self.plan.check_ready()

    def test_rest_only_after_an_exercise(self):
        with self.assertRaises(InvalidPlanError):
            self.plan.add_rest(30)
        self.plan.add_exercise("pushup", 10)
        self.plan.add_rest(30)
        with self.assertRaises(InvalidPlanError):
            self.plan.add_rest(30)

    def test_exercise_only_after_a_rest(self):
        self.assertTrue(self.plan.can_add_exercise)
        self.plan.add_exercise("pushup", 10)
        self.assertTrue(self.plan.can_add_rest)
        with self.assertRaises(InvalidPlanError):
            self.plan.add_exercise("biceps_curl", 10)
        self.plan.add_rest(30)
        self.assertTrue(self.plan.can_add_exercise)
        self.plan.add_exercise("biceps_curl", 10)
        self.plan.check_ready()

    def test_removing_a_rest_between_exercises_is_caught_at_start(self):
        self.plan.add_exercise("pushup", 10)
        self.plan.add_rest(30)
        self.plan.add_exercise("biceps_curl", 10)
        self.plan.remove(1)  # pushup, curl
        with self.assertRaisesRegex(InvalidPlanError, "rest between"):
            self.plan.check_ready()

    def test_plan_ending_with_rest_cant_start(self):
        self.plan.add_exercise("pushup", 10)
        self.plan.add_rest(30)
        with self.assertRaises(InvalidPlanError):
            self.plan.check_ready()

    def test_removing_between_rests_is_caught_at_start(self):
        for add in (lambda: self.plan.add_exercise("pushup", 10), lambda: self.plan.add_rest(30),
                    lambda: self.plan.add_exercise("pushup", 10), lambda: self.plan.add_rest(30),
                    lambda: self.plan.add_exercise("pushup", 10)):
            add()
        self.plan.remove(2)  # leaves two rests next to each other
        with self.assertRaisesRegex(InvalidPlanError, "next to each other"):
            self.plan.check_ready()

class TestPlanJson(unittest.TestCase):
    def test_default_plan_loads(self):
        plan = load_default_plan(LIBRARY)
        self.assertEqual(plan.to_json(), json.loads(DEFAULT_PLAN_PATH.read_text()))
        plan.check_ready()

    def test_round_trip(self):
        data = [{"name": "pushup", "reps": 10},
                {"name": "rest_period", "duration": 30},
                {"name": "biceps_curl", "reps": 12}]
        self.assertEqual(WorkoutPlan.from_json(data, LIBRARY).to_json(), data)

    def test_malformed_json_is_rejected(self):
        for bad in ({}, "pushup", [1], [{"reps": 10}],
                    [{"name": "pushup"}],
                    [{"name": "pushup", "reps": 10, "goal_reps": 3}],
                    [{"name": "pushup", "reps": 10, "weight": 15}],
                    [{"name": "rest_period", "duration": 30, "reps": 1}],
                    [{"name": "pushup", "reps": "10"}],
                    [{"name": "squat", "reps": 10}]):
            with self.subTest(bad), self.assertRaises(InvalidPlanError):
                WorkoutPlan.from_json(bad, LIBRARY)

    def test_save_and_load_round_trip(self):
        plan = WorkoutPlan(LIBRARY)
        plan.add_exercise("pushup", 10)
        plan.add_rest(30)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "my_plan.json"
            save_plan_file(plan, path)
            self.assertEqual(load_plan_file(path, LIBRARY).entries, plan.entries)

    def test_save_to_bad_path_is_rejected(self):
        with self.assertRaises(InvalidPlanError):
            save_plan_file(WorkoutPlan(LIBRARY), Path("/no/such/folder/plan.json"))

    def test_unreadable_or_non_json_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json")
            for path in (bad, Path(tmp) / "missing.json"):
                with self.subTest(path.name), self.assertRaises(InvalidPlanError):
                    load_plan_file(path, LIBRARY)

if __name__ == "__main__":
    unittest.main()
