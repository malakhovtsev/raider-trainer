import re

USERNAME_PATTERN = re.compile(r"^[a-z]{8}$")
PASSWORD_PATTERN = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{12}$"
)

def is_valid_username(username: str) -> bool:
    """True if username is exactly 8 lowercase letters (a-z)."""
    return bool(USERNAME_PATTERN.match(username))

def is_valid_password(password: str) -> bool:
    """True if password is exactly 12 characters with an uppercase letter, lowercase letter, digit and special character."""
    return bool(PASSWORD_PATTERN.match(password))
