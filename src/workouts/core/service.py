import json
from datetime import datetime
from pathlib import Path

from .models import Workout
from ..data.repository import StoredWorkout, WorkoutRepository
from .report import load_report_file, parse_report, to_report

class WorkoutService:
    """Save, list and delete a user's finished workouts. This is the class a front end uses.

    Create it once at startup, after the AuthService: ``WorkoutService(WorkoutRepository())``.
    """

    def __init__(self, repository: WorkoutRepository):
        """
        Args:
            repository: Where workouts are stored.
        """
        self._repo = repository

    def save_workout(self, username: str, report: list) -> Workout:
        """Validate a performance report and save it as a finished workout.

        Args:
            username: The logged-in user the workout belongs to.
            report: Decoded performance report JSON: a list of exercises and rest periods.

        Returns:
            The saved Workout.

        Raises:
            InvalidReportError: If the report is malformed; str(error) is display-ready.
            UnknownUserError: If no account has that username.
        """
        entries = parse_report(report)
        completed_at = datetime.now().replace(microsecond=0)
        workout_id = self._repo.add(
            username, completed_at.isoformat(), json.dumps(to_report(entries))
        )
        return Workout(workout_id, username, completed_at, entries)

    def import_report_file(self, username: str, path: str | Path) -> Workout:
        """Read a performance report JSON file and save it. Same as save_workout otherwise.

        Raises:
            InvalidReportError: If the file can't be read, isn't JSON, or is malformed.
            UnknownUserError: If no account has that username.
        """
        return self.save_workout(username, load_report_file(path))

    def list_workouts(self, username: str) -> list[Workout]:
        """Get a user's saved workouts, newest first."""
        return [self._to_workout(s) for s in self._repo.list_for_user(username)]

    def delete_workout(self, username: str, workout_id: int) -> bool:
        """Delete one of the user's workouts.

        Returns:
            True if it was deleted. False if no such workout belongs to this user.
        """
        return self._repo.delete(username, workout_id)

    @staticmethod
    def _to_workout(stored: StoredWorkout) -> Workout:
        return Workout(
            stored.id,
            stored.username,
            datetime.fromisoformat(stored.completed_at),
            parse_report(json.loads(stored.report)),
        )
