from auth.core import User
from planning.core import InvalidPlanError, WorkoutPlan, load_default_plan
from workouts.core import (
    SAMPLE_REPORT_PATH, Entry, InvalidReportError, RestPeriod, Workout, WorkoutService,
)
from .menu import Menu
from .plan_menu import EXERCISE_IDS, PlanMenu

NO_SUCH_WORKOUT_MESSAGE = "No such workout."
DATE_FORMAT = "%Y-%m-%d %H:%M"

class WorkoutMenu(Menu):
    def __init__(self, workouts: WorkoutService, user: User) -> None:
        super().__init__()
        self._workouts = workouts
        self._user = user
        self.title = f"Welcome, {user.username}!"

    def _options(self):
        return {
            "1": ("List workouts", self._list_workouts),
            "2": ("Import performance report", self._import_report),
            "3": ("Delete workout", self._delete_workout),
            "4": ("Begin new workout", self._begin_workout),
            "5": ("Log out", self._close),
        }

    def _list_workouts(self) -> None:
        workouts = self._workouts.list_workouts(self._user.username)
        if not workouts:
            print("No saved workouts yet.")
        for workout in workouts:
            print(self._format_workout(workout))

    def _import_report(self) -> None:
        path = input(f"Report file [{SAMPLE_REPORT_PATH.name}]: ").strip() or SAMPLE_REPORT_PATH
        try:
            workout = self._workouts.import_report_file(self._user.username, path)
        except InvalidReportError as e:
            print(e)
            return
        print(f"Saved workout #{workout.id}.")

    def _begin_workout(self) -> None:
        if input("Plan your own workout? (y/n): ").strip().lower().startswith("y"):
            PlanMenu(WorkoutPlan(EXERCISE_IDS), "Plan workout").run()
            return
        try:
            plan = load_default_plan(EXERCISE_IDS)
        except InvalidPlanError as e:
            print(e)
            return
        PlanMenu(plan, "Default workout").run()

    def _delete_workout(self) -> None:
        text = input("Workout #: ").strip().lstrip("#")
        if text.isdigit() and self._workouts.delete_workout(self._user.username, int(text)):
            print(f"Workout #{text} deleted.")
        else:
            print(NO_SUCH_WORKOUT_MESSAGE)

    @classmethod
    def _format_workout(cls, workout: Workout) -> str:
        lines = [f"\n#{workout.id}  {workout.completed_at.strftime(DATE_FORMAT)}"]
        lines += [f"    {cls._format_entry(entry)}" for entry in workout.entries]
        return "\n".join(lines)

    @staticmethod
    def _format_entry(entry: Entry) -> str:
        if isinstance(entry, RestPeriod):
            return f"{'rest':<14} {entry.duration}s"
        weight = f", weight {entry.weight:g}" if entry.weight is not None else ""
        performance = f"{entry.performance:.0f}%" if entry.performance is not None else "-"
        return (f"{entry.name:<14} {entry.reps_complete} done, {entry.reps_failed} failed"
                f"{weight}, {performance}")
