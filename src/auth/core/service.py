import hashlib
import hmac
import os

from .models import AuthCode, AuthResult, User
from ..data.repository import StoredUser, UserRepository, UsernameTakenError
from .validation import is_valid_password, is_valid_username

MAX_FAILED_ATTEMPTS = 3

# Hardcoded demo admin so someone can always unlock accounts; change before real use
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "Admin#Pass13"

class AuthService:
    """Registration, login, account locking and admin actions. This is the class a front end uses.

    Create it once at startup: ``AuthService(UserRepository())``. It seeds the default
    admin account if it does not exist yet.
    """

    def __init__(self, repository: UserRepository):
        """
        Args:
            repository: Where accounts are stored.
        """
        self._repo = repository
        if self._repo.get(DEFAULT_ADMIN_USERNAME) is None:
            self._add_user(DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD, is_admin=True)

    def register(self, username: str, password: str) -> AuthResult:
        """Create a regular (non-admin) account.

        Args:
            username: Exactly 8 lowercase letters.
            password: Exactly 12 characters with at least one uppercase letter,
                lowercase letter, digit and special character.

        Returns:
            AuthResult with code REGISTERED and user set on success (the new user counts
            as logged in), or INVALID_USERNAME, INVALID_PASSWORD or USERNAME_TAKEN on failure.
        """
        if not is_valid_username(username):
            return AuthResult(False, AuthCode.INVALID_USERNAME,
                              "Username must be exactly 8 lowercase letters.")
        if not is_valid_password(password):
            return self._invalid_password()
        try:
            self._add_user(username, password, is_admin=False)
        except UsernameTakenError:
            return AuthResult(False, AuthCode.USERNAME_TAKEN, "That username is already taken.")
        return AuthResult(True, AuthCode.REGISTERED, "Account created.",
                          user=User(username, is_admin=False, locked=False))

    def login(self, username: str, password: str) -> AuthResult:
        """Check credentials.

        A regular user is locked after 3 wrong passwords in a row; a successful login
        resets the count. Admins are never locked.

        Args:
            username: The account name.
            password: The plain-text password.

        Returns:
            AuthResult. On success ok is True, code is LOGGED_IN and user is set.
            On failure code is INVALID_CREDENTIALS (attempts_left says how many
            tries remain), ACCOUNT_JUST_LOCKED, or ACCOUNT_LOCKED.
        """
        stored = self._repo.get(username)
        if stored is None:
            return AuthResult(False, AuthCode.INVALID_CREDENTIALS, "Invalid username or password.")
        if stored.locked:
            return AuthResult(False, AuthCode.ACCOUNT_LOCKED,
                              "Account is locked. Contact an admin to unlock it.")

        attempt = self._hash_password(password, stored.salt)
        if hmac.compare_digest(attempt, stored.password_hash):
            self._repo.reset_failed_attempts(username)
            return AuthResult(True, AuthCode.LOGGED_IN, "Logged in.", user=self._to_user(stored))

        # admins are never locked, otherwise nobody could unlock accounts
        if stored.is_admin:
            return AuthResult(False, AuthCode.INVALID_CREDENTIALS, "Invalid username or password.")
        failed = stored.failed_attempts + 1
        locked = failed >= MAX_FAILED_ATTEMPTS
        self._repo.set_failed_attempts(username, failed, locked)
        if locked:
            return AuthResult(False, AuthCode.ACCOUNT_JUST_LOCKED,
                              "Too many failed attempts. Account is now locked.",
                              attempts_left=0)
        left = MAX_FAILED_ATTEMPTS - failed
        return AuthResult(False, AuthCode.INVALID_CREDENTIALS,
                          f"Invalid username or password. {left} attempt(s) left.",
                          attempts_left=left)

    def list_users(self) -> list[User]:
        """Get all regular accounts, including their locked status. Admin accounts are not listed.

        Intended for the admin panel; this method does not check who is calling.
        """
        return [self._to_user(s) for s in self._repo.list_all() if not s.is_admin]

    def lock_user(self, username: str) -> bool:
        """Lock a regular account so it cannot log in until unlocked.

        Args:
            username: The account to lock.

        Returns:
            True if the account was locked. False if it does not exist or is an admin.
        """
        return self._repo.set_locked(username, True)

    def unlock_user(self, username: str) -> bool:
        """Unlock a regular account and reset its failed-login count.

        Args:
            username: The account to unlock.

        Returns:
            True if the account was unlocked. False if it does not exist or is an admin.
        """
        return self._repo.set_locked(username, False)

    def reset_password(self, username: str, new_password: str) -> AuthResult:
        """Set a new password for a regular account, and unlock it.

        Intended for the admin panel; this method does not check who is calling.

        Args:
            username: The account to reset.
            new_password: Must meet the same rules as at registration.

        Returns:
            AuthResult with code PASSWORD_RESET on success, or INVALID_PASSWORD or
            NO_SUCH_USER (also for admin accounts) on failure.
        """
        if not is_valid_password(new_password):
            return self._invalid_password()
        salt = os.urandom(16)
        if not self._repo.set_password(username, self._hash_password(new_password, salt), salt):
            return AuthResult(False, AuthCode.NO_SUCH_USER, "No such regular user.")
        return AuthResult(True, AuthCode.PASSWORD_RESET, f"Password reset; {username} is unlocked.")

    @staticmethod
    def _invalid_password() -> AuthResult:
        return AuthResult(False, AuthCode.INVALID_PASSWORD,
                          "Password must be exactly 12 characters with at least one "
                          "uppercase, lowercase, digit and special character.")

    def _add_user(self, username: str, password: str, is_admin: bool) -> None:
        salt = os.urandom(16)
        self._repo.add(username, self._hash_password(password, salt), salt, is_admin)

    @staticmethod
    def _hash_password(password: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)

    @staticmethod
    def _to_user(stored: StoredUser) -> User:
        return User(stored.username, stored.is_admin, stored.locked)
