from auth.core import AuthService, User
from planning.core import InvalidPlanError, WorkoutPlan, load_default_plan
from workouts.core import (
    SAMPLE_REPORT_PATH, InvalidReportError, Workout, WorkoutService,
)
from .admin_menu import AdminMenu
from .console import prompt_credentials
from .formatting import ask_yes_no, format_result
from .menu import Menu
from .plan_menu import EXERCISE_IDS, PlanMenu
from .session_runner import SessionRunner

NO_SUCH_WORKOUT_MESSAGE = "No such workout."
DATE_FORMAT = "%Y-%m-%d %H:%M"

class HomeMenu(Menu):
    """The homescreen, where the app starts. Everyone starts as a guest (user is None).

    Guests get everything except storage: they can do workouts but not save or view them.
    Logging in or creating an account switches to that user; an admin login opens the
    admin panel instead and comes back here as a guest.
    """

    title = "Raider Tracker"

    def __init__(self, auth: AuthService, workouts: WorkoutService) -> None:
        super().__init__()
        self._auth = auth
        self._workouts = workouts
        self._user: User | None = None

    def _options(self):
        actions = [("Begin new workout", self._begin_workout)]
        if self._user:
            actions += [
                ("List workouts", self._list_workouts),
                ("Import performance report", self._import_report),
                ("Delete workout", self._delete_workout),
                ("Log out", self._log_out),
            ]
        else:
            actions += [
                ("Log in", self._log_in),
                ("Create account", self._register),
            ]
        actions.append(("Quit", self._close))
        return {str(number): action for number, action in enumerate(actions, start=1)}

    def _on_open(self) -> None:
        self._greet()

    def _greet(self) -> None:
        print(f"Welcome, {self._user.username if self._user else 'guest'}!")

    def _log_in(self) -> None:
        result = self._auth.login(*prompt_credentials())
        if not result.ok:
            print(result.message)
        elif result.user.is_admin:
            AdminMenu(self._auth).run()
            print("\nBack on the homescreen.")
            self._greet()
        else:
            self._user = result.user
            self._greet()

    def _register(self) -> None:
        result = self._auth.register(*prompt_credentials())
        print(result.message)
        if result.ok:
            self._user = result.user
            self._greet()

    def _log_out(self) -> None:
        self._user = None
        print("Logged out.")
        self._greet()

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
        if ask_yes_no("Plan your own workout?"):
            plan, title = WorkoutPlan(EXERCISE_IDS), "Plan workout"
        else:
            try:
                plan, title = load_default_plan(EXERCISE_IDS), "Default workout"
            except InvalidPlanError as e:
                print(e)
                return
        menu = PlanMenu(plan, title)
        menu.run()
        if menu.started:
            SessionRunner(plan, self._workouts, self._user).run()

    def _delete_workout(self) -> None:
        text = input("Workout #: ").strip().lstrip("#")
        if text.isdigit() and self._workouts.delete_workout(self._user.username, int(text)):
            print(f"Workout #{text} deleted.")
        else:
            print(NO_SUCH_WORKOUT_MESSAGE)

    @staticmethod
    def _format_workout(workout: Workout) -> str:
        lines = [f"\n#{workout.id}  {workout.completed_at.strftime(DATE_FORMAT)}"]
        lines += [f"    {format_result(entry)}" for entry in workout.entries]
        return "\n".join(lines)
