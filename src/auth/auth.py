import re

USERNAME_PATTERN = re.compile(r"^[a-z]{8}$")
PASSWORD_PATTERN = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{12}$"
)

def is_valid_username(username: str) -> bool:
    return bool(USERNAME_PATTERN.match(username))

def is_valid_password(password: str) -> bool:
    return bool(PASSWORD_PATTERN.match(password))
