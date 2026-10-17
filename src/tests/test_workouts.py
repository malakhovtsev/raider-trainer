import json
import tempfile
import unittest
from pathlib import Path

from auth.core import AuthService, UserRepository
from workouts.core import (
    SAMPLE_REPORT_PATH, ExerciseResult, InvalidReportError, RestPeriod, UnknownUserError,
    WorkoutRepository, WorkoutService, parse_report,
)

def exercise(**overrides) -> dict:
    item = {"name": "db_press", "reps_complete": 6, "reps_failed": 2}
    item.update(overrides)
    return item

class TestParseReport(unittest.TestCase):
    def test_sample_report_parses(self):
        entries = parse_report(json.loads(SAMPLE_REPORT_PATH.read_text()))
        self.assertEqual(entries, (
            ExerciseResult("biceps_curl", 10, 2, 15),
            RestPeriod(30),
            ExerciseResult("db_press", 6, 2),
        ))

    def test_weight_is_optional(self):
        self.assertIsNone(parse_report([exercise()])[0].weight)

    def test_non_list_or_empty_report_is_invalid(self):
        for report in ({}, [], "biceps_curl", {"exercises": [exercise()]}):
            with self.assertRaises(InvalidReportError):
                parse_report(report)

    def test_missing_field_is_invalid(self):
        item = exercise()
        del item["reps_failed"]
        with self.assertRaisesRegex(InvalidReportError, "reps_failed"):
            parse_report([item])

    def test_unknown_field_is_invalid(self):
        with self.assertRaisesRegex(InvalidReportError, "reps_completed"):
            parse_report([exercise(reps_completed=6)])

    def test_bad_values_are_invalid(self):
        for bad in ({"reps_complete": -1}, {"reps_complete": 1.5}, {"reps_complete": True},
                    {"weight": "15"}, {"weight": -1}):
            with self.subTest(bad), self.assertRaises(InvalidReportError):
                parse_report([exercise(**bad)])

    def test_performance_is_computed_not_stored(self):
        self.assertAlmostEqual(ExerciseResult("biceps_curl", 10, 2).performance, 83.333, places=3)
        self.assertEqual(ExerciseResult("pushup", 5, 0).performance, 100)
        self.assertIsNone(ExerciseResult("pushup", 0, 0).performance)
        with self.assertRaisesRegex(InvalidReportError, "performance"):
            parse_report([exercise(performance=75)])

    def test_rest_period_needs_only_duration(self):
        with self.assertRaises(InvalidReportError):
            parse_report([{"name": "rest_period", "duration": 30, "weight": 5}])

class TestWorkoutService(unittest.TestCase):
    PW = "Abcdefg1!xyz"

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        db = Path(self._tmp.name) / "test.db"
        self.users = UserRepository(db)
        auth = AuthService(self.users)
        auth.register("abcdefgh", self.PW)
        auth.register("zyxwvuts", self.PW)
        self.repo = WorkoutRepository(db)
        self.workouts = WorkoutService(self.repo)

    def tearDown(self):
        self.repo.close()
        self.users.close()
        self._tmp.cleanup()

    def test_import_and_list(self):
        saved = self.workouts.import_report_file("abcdefgh", SAMPLE_REPORT_PATH)
        self.assertEqual(self.workouts.list_workouts("abcdefgh"), [saved])

    def test_list_is_newest_first(self):
        first = self.workouts.import_report_file("abcdefgh", SAMPLE_REPORT_PATH)
        second = self.workouts.import_report_file("abcdefgh", SAMPLE_REPORT_PATH)
        ids = [w.id for w in self.workouts.list_workouts("abcdefgh")]
        self.assertEqual(ids, [second.id, first.id])

    def test_users_only_see_their_own_workouts(self):
        self.workouts.import_report_file("abcdefgh", SAMPLE_REPORT_PATH)
        self.assertEqual(self.workouts.list_workouts("zyxwvuts"), [])

    def test_delete(self):
        saved = self.workouts.import_report_file("abcdefgh", SAMPLE_REPORT_PATH)
        self.assertTrue(self.workouts.delete_workout("abcdefgh", saved.id))
        self.assertEqual(self.workouts.list_workouts("abcdefgh"), [])
        self.assertFalse(self.workouts.delete_workout("abcdefgh", saved.id))

    def test_cannot_delete_another_users_workout(self):
        saved = self.workouts.import_report_file("abcdefgh", SAMPLE_REPORT_PATH)
        self.assertFalse(self.workouts.delete_workout("zyxwvuts", saved.id))
        self.assertEqual(len(self.workouts.list_workouts("abcdefgh")), 1)

    def test_unknown_user_rejected(self):
        with self.assertRaises(UnknownUserError):
            self.workouts.import_report_file("nobodyxx", SAMPLE_REPORT_PATH)

    def test_unreadable_or_non_json_file_is_invalid(self):
        bad = Path(self._tmp.name) / "bad.json"
        bad.write_text("{not json")
        for path in (bad, Path(self._tmp.name) / "missing.json"):
            with self.subTest(path.name), self.assertRaises(InvalidReportError):
                self.workouts.import_report_file("abcdefgh", path)

if __name__ == "__main__":
    unittest.main()
