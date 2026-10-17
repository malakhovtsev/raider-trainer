from auth.core import AuthService
from .console import read_password
from .menu import Menu

NO_SUCH_USER_MESSAGE = "No such regular user."
LOCKED_LABEL = "LOCKED"
ACTIVE_LABEL = "ok"

class AdminMenu(Menu):
    title = "Admin panel"

    def __init__(self, auth: AuthService) -> None:
        super().__init__()
        self._auth = auth

    def _options(self):
        return {
            "1": ("List users", self._list_users),
            "2": ("Lock user", self._lock_user),
            "3": ("Unlock user", self._unlock_user),
            "4": ("Reset password", self._reset_password),
            "5": ("Log out", self._close),
        }

    def _list_users(self) -> None:
        print(f"\n{'USERNAME':<10} STATUS")
        for user in self._auth.list_users():
            status = LOCKED_LABEL if user.locked else ACTIVE_LABEL
            print(f"{user.username:<10} {status}")

    def _lock_user(self) -> None:
        username = input("Username: ").strip()
        if self._auth.lock_user(username):
            print(f"{username} locked.")
        else:
            print(NO_SUCH_USER_MESSAGE)

    def _unlock_user(self) -> None:
        username = input("Username: ").strip()
        if self._auth.unlock_user(username):
            print(f"{username} unlocked.")
        else:
            print(NO_SUCH_USER_MESSAGE)

    def _reset_password(self) -> None:
        username = input("Username: ").strip()
        print(self._auth.reset_password(username, read_password("New password: ")).message)
