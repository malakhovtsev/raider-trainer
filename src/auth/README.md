# Auth

Accounts, login, lockout and admin actions for Raider Tracker. Accounts are stored in a local SQLite file; no dependencies beyond Python 3.10+.

## For the front end

**Import only from `auth.core`.** It has no printing or input, so a GUI can call it directly. Everything else in this folder is internal or for development (see [Layout](#layout)).

```python
from auth.core import AuthService, UserRepository

auth = AuthService(UserRepository())   # once at startup; creates the database and the default admin

result = auth.login(username, password)
if result.ok:
    if result.user.is_admin:
        show_admin_panel(auth.list_users())
    else:
        show_home(result.user)
else:
    show_error(result.message)
```

Hover any of these names in your editor for full docs; they all have docstrings.

### `AuthService`

| Method | Returns |
|---|---|
| `register(username, password)` | `AuthResult`; `.user` is set on success, so the new user is logged in |
| `login(username, password)` | `AuthResult`; `.user` is set on success |
| `list_users()` | `list[User]`: regular users only, admins excluded |
| `lock_user(username)` | `bool`: locks the account; `False` if no such regular user |
| `unlock_user(username)` | `bool`: unlocks the account and clears failed attempts; `False` if no such regular user |
| `reset_password(username, new_password)` | `AuthResult`: sets a new password and unlocks the account |

### Data types

- `User`: `username`, `is_admin`, `locked`. Never contains password data.
- `AuthResult`: `ok`, `code`, `message`, `user`, `attempts_left`.
  - `message` is English text you can show as-is.
  - `code` is an `AuthCode` enum. Branch on it (for styling, translation, focusing a field) instead of parsing `message`:

| `AuthCode` | Meaning |
|---|---|
| `REGISTERED` | Account created; `result.user` is set |
| `INVALID_USERNAME` | Not exactly 8 lowercase letters |
| `INVALID_PASSWORD` | Doesn't meet the password rules |
| `USERNAME_TAKEN` | Account already exists |
| `LOGGED_IN` | Credentials correct; `result.user` is set |
| `INVALID_CREDENTIALS` | Wrong password or unknown username; `attempts_left` is set for regular users |
| `ACCOUNT_JUST_LOCKED` | This failed attempt locked the account |
| `ACCOUNT_LOCKED` | Already locked; an admin must unlock it |
| `PASSWORD_RESET` | `reset_password` succeeded; the account is unlocked |
| `NO_SUCH_USER` | `reset_password` found no regular account with that name (admins can't be reset) |

`is_valid_username(text)` and `is_valid_password(text)` are also exported from `auth.core`, handy for live form validation before calling `register`.

### Things to know

- **Admin actions are not permission-checked.** `list_users`, `lock_user`, `unlock_user` and `reset_password` don't verify who is calling. Only show them to a user whose login returned `is_admin=True`.
- **Hashing is slow on purpose** (about 0.1s per `login`/`register`). On the Qt GUI thread this briefly freezes the window; use a worker thread if that matters. Create the `AuthService` on the thread that uses it, since the SQLite connection is bound to its thread.
- **Database location.** By default the file is `data/raider.db` at the repo root (git-ignored), shared with [workouts](../workouts/README.md); the path is set in `src/database.py`. Pass a path to choose another: `UserRepository("path/to/raider.db")`. A bundled `.exe` should pass a path in a per-user folder (for example under `%APPDATA%`), otherwise the file may be lost on exit. `UserRepository(":memory:")` gives a throwaway database for tests.
- **Default admin.** The first run creates the admin below. It's hardcoded in `core/service.py` (`DEFAULT_ADMIN_USERNAME`, `DEFAULT_ADMIN_PASSWORD`); change it before real use. Admins can't be created from the UI.

| Username | Password |
|---|---|
| `admin` | `Admin#Pass13` |

## Rules

- **Username:** exactly 8 lowercase letters.
- **Password:** exactly 12 characters with at least one uppercase, one lowercase, one digit and one special character.
- **Lockout:** 3 wrong passwords in a row lock the account. A successful login resets the counter. A locked account is rejected even with the correct password until an admin unlocks it.
- **Admins are never locked**, so there is always someone who can unlock accounts.
- Passwords are stored as salted PBKDF2 hashes, never as plain text.

## Layout

| Folder | Purpose | Front end needs it? |
|---|---|---|
| `core/` | `AuthService`, `User`, `AuthResult`, `AuthCode`, validators. Its `__init__.py` is the public API | **Yes, only this** |
| `data/` | `UserRepository`: all SQLite access. Re-exported by `core`, so no direct import is needed | No |
| `tests/` | Unit tests | No |

## Tests

```
cd src
python3 -m unittest auth.tests.test_auth
```
