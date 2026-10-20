from dataclasses import dataclass
from enum import Enum

class AuthCode(Enum):
    """Machine-readable outcome of register() or login(). Branch on this, not on the message text."""

    REGISTERED = "registered"
    """Account created; the user is logged in."""
    INVALID_USERNAME = "invalid_username"
    """Username is not exactly 8 lowercase letters."""
    INVALID_PASSWORD = "invalid_password"
    """Password does not meet the 12-character complexity rules."""
    USERNAME_TAKEN = "username_taken"
    """An account with that username already exists."""
    LOGGED_IN = "logged_in"
    """Credentials were correct."""
    INVALID_CREDENTIALS = "invalid_credentials"
    """Wrong password, or the username does not exist (deliberately indistinguishable)."""
    ACCOUNT_LOCKED = "account_locked"
    """The account was already locked before this attempt, so the password was not checked."""
    ACCOUNT_JUST_LOCKED = "account_just_locked"
    """This failed attempt was the last allowed one and has locked the account."""
    PASSWORD_RESET = "password_reset"
    """An admin set a new password; the account is unlocked."""
    NO_SUCH_USER = "no_such_user"
    """No regular account has that username (admin accounts can't be reset)."""

@dataclass(frozen=True)
class User:
    """A user account as shown to the front end (never includes password data).

    Attributes:
        username: The account name.
        is_admin: True for admin accounts.
        locked: True if the account is locked and cannot log in until an admin unlocks it.
    """
    username: str
    is_admin: bool
    locked: bool

@dataclass(frozen=True)
class AuthResult:
    """Result of register() or login().

    Attributes:
        ok: True if the operation succeeded.
        code: What happened, as an AuthCode. Branch on this.
        message: Ready-to-display English text describing the outcome.
        user: The logged-in user. Only set when login or register succeeds, otherwise None.
        attempts_left: Failed logins remaining before the account locks.
            Only set after a failed login for a regular user, otherwise None.
    """
    ok: bool
    code: AuthCode
    message: str
    user: User | None = None
    attempts_left: int | None = None
