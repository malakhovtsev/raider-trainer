from auth.core import AuthService, User
from planning.core import InvalidPlanError, WorkoutPlan, load_default_plan
from workouts.core import WorkoutService
from .admin_menu import AdminMenu
from .console import ask_yes_no, prompt_credentials
from .formatting import format_plan_entry
from .menu import Menu
from .plan_menu import PlanMenu
from .saved_workouts_menu import SavedWorkoutsMenu
from .session_runner import SessionRunner

# stand-in for the exercise library until it's in main; the app will pass the library's ids
EXERCISE_IDS = ("pushup", "biceps_curl", "db_press")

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
                ("View saved workouts", lambda: SavedWorkoutsMenu(self._workouts, self._user).run()),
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

    def _begin_workout(self) -> None:
        if ask_yes_no("Plan your own workout?"):
            plan = WorkoutPlan(EXERCISE_IDS)
            menu = PlanMenu(plan, "Plan workout")
            menu.run()
            if not menu.started:
                return
        else:
            # the default workout starts right away, as in the flowchart
            try:
                plan = load_default_plan(EXERCISE_IDS)
            except InvalidPlanError as e:
                print(e)
                return
            print("\nDefault workout:")
            for entry in plan.entries:
                print(f"  {format_plan_entry(entry)}")
        SessionRunner(plan, self._workouts, self._user).run()
