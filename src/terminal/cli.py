from auth.core import AuthService, User, UserRepository
from .admin_menu import AdminMenu
from .console import prompt_credentials
from .menu import Menu

class MainMenu(Menu):
    title = "Raider Tracker"

    def __init__(self, auth: AuthService) -> None:
        super().__init__()
        self._auth = auth

    def _options(self):
        return {
            "1": ("Log in", self._log_in),
            "2": ("Create account", self._register),
            "3": ("Quit", self._close),
        }

    def _log_in(self) -> None:
        result = self._auth.login(*prompt_credentials())
        if not result.ok:
            print(result.message)
        elif result.user.is_admin:
            AdminMenu(self._auth).run()
        else:
            self._show_user_welcome(result.user)

    def _register(self) -> None:
        result = self._auth.register(*prompt_credentials())
        print(result.message + (" You can log in now." if result.ok else ""))

    @staticmethod
    def _show_user_welcome(user: User) -> None:
        print(f"\nWelcome, {user.username}! (workout features coming soon)")

def main() -> None:
    MainMenu(AuthService(UserRepository())).run()

if __name__ == "__main__":
    main()
