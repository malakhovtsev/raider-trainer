from auth.core import User
from workouts.core import SAMPLE_REPORT_PATH, InvalidReportError, WorkoutService
from .console import read_int
from .formatting import format_workout
from .menu import Menu

class SavedWorkoutsMenu(Menu):
    """The flowchart's "View Saved Data" screen. Logged-in users only."""

    title = "Saved workouts"

    def __init__(self, workouts: WorkoutService, user: User) -> None:
        super().__init__()
        self._workouts = workouts
        self._user = user

    def _options(self):
        return {
            "1": ("List workouts", self._list),
            "2": ("Import performance report", self._import),
            "3": ("Delete workout", self._delete),
            "4": ("Back", self._close),
        }

    def _on_open(self) -> None:
        self._list()

    def _list(self) -> None:
        workouts = self._workouts.list_workouts(self._user.username)
        if not workouts:
            print("No saved workouts yet.")
        for workout in workouts:
            print("\n" + format_workout(workout))

    def _import(self) -> None:
        path = input(f"Report file [{SAMPLE_REPORT_PATH.name}]: ").strip() or SAMPLE_REPORT_PATH
        try:
            workout = self._workouts.import_report_file(self._user.username, path)
        except InvalidReportError as e:
            print(e)
            return
        print(f"Saved workout #{workout.id}.")

    def _delete(self) -> None:
        workout_id = read_int("Workout #: ")
        if self._workouts.delete_workout(self._user.username, workout_id):
            print(f"Workout #{workout_id} deleted.")
        else:
            print("No such workout.")
