from auth.core import AuthService, UserRepository
from workouts.core import WorkoutRepository, WorkoutService
from .admin_menu import AdminMenu
from .console import prompt_credentials
from .home_menu import HomeMenu
from .menu import Menu

class MainMenu(Menu):
    title = "Raider Tracker"

    def __init__(self, auth: AuthService, workouts: WorkoutService) -> None:
        super().__init__()
        self._auth = auth
        self._workouts = workouts

    def _options(self):
        return {
            "1": ("Log in", self._log_in),
            "2": ("Create account", self._register),
            "3": ("Continue as guest", self._continue_as_guest),
            "4": ("Quit", self._close),
        }

    def _log_in(self) -> None:
        result = self._auth.login(*prompt_credentials())
        if not result.ok:
            print(result.message)
        elif result.user.is_admin:
            AdminMenu(self._auth).run()
        else:
            HomeMenu(self._workouts, result.user).run()

    def _continue_as_guest(self) -> None:
        HomeMenu(self._workouts, None).run()

    def _register(self) -> None:
        result = self._auth.register(*prompt_credentials())
        print(result.message + (" You can log in now." if result.ok else ""))

def main() -> None:
    # auth first: it creates the users table that workouts point at
    auth = AuthService(UserRepository())
    MainMenu(auth, WorkoutService(WorkoutRepository())).run()

if __name__ == "__main__":
    main()
