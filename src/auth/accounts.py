from dataclasses import dataclass
from pathlib import Path

from formats import DATA_DIR, read_json_file
from .validation import is_valid_password, is_valid_username

# the hardcoded admin and user accounts, created on first start
DEFAULT_ACCOUNTS_PATH = DATA_DIR / "accounts.json"

@dataclass(frozen=True)
class Account:
    """A hardcoded account from the accounts file."""
    username: str
    password: str
    is_admin: bool = False

class InvalidAccountsError(ValueError):
    """The accounts file is not valid. str(error) is ready-to-display English text."""

def load_accounts(path: str | Path = DEFAULT_ACCOUNTS_PATH) -> list[Account]:
    """Read the accounts file: a list of {"username", "password", optional "admin": true}.

    Regular accounts must follow the username and password rules; admins don't have to.

    Raises:
        InvalidAccountsError: If the file can't be read or an account is invalid.
    """
    data = read_json_file(path, InvalidAccountsError)
    if not isinstance(data, list):
        raise InvalidAccountsError(f"{path} must be a list of accounts.")
    return [_parse_account(i, item) for i, item in enumerate(data, start=1)]

def _parse_account(index: int, item) -> Account:
    if (not isinstance(item, dict) or not isinstance(item.get("username"), str)
            or not isinstance(item.get("password"), str)):
        raise InvalidAccountsError(f'Account {index} needs a "username" and a "password".')
    account = Account(item["username"], item["password"], item.get("admin") is True)
    if not account.is_admin and not (
            is_valid_username(account.username) and is_valid_password(account.password)):
        raise InvalidAccountsError(
            f"Account {index} ({account.username}) doesn't follow the username/password rules.")
    return account
