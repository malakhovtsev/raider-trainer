import sqlite3
from dataclasses import dataclass

from database import DEFAULT_DB_PATH, connect

class UsernameTakenError(Exception):
    pass

@dataclass(frozen=True)
class StoredUser:
    username: str
    password_hash: bytes
    salt: bytes
    is_admin: bool
    locked: bool
    failed_attempts: int

class UserRepository:
    """SQLite storage for user accounts. All SQL lives here."""

    def __init__(self, db_path=DEFAULT_DB_PATH):
        """
        Args:
            db_path: Path of the database file, created if missing. Defaults to
                data/raider.db at the repo root. Use ":memory:" for a throwaway database.
        """
        self._conn = connect(db_path)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                username        TEXT PRIMARY KEY,
                password_hash   BLOB NOT NULL,
                salt            BLOB NOT NULL,
                is_admin        INTEGER NOT NULL DEFAULT 0,
                locked          INTEGER NOT NULL DEFAULT 0,
                failed_attempts INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def get(self, username: str) -> StoredUser | None:
        row = self._conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        return self._to_stored(row) if row else None

    def list_all(self) -> list[StoredUser]:
        rows = self._conn.execute("SELECT * FROM users ORDER BY username").fetchall()
        return [self._to_stored(r) for r in rows]

    def add(self, username: str, password_hash: bytes, salt: bytes, is_admin: bool) -> None:
        try:
            self._conn.execute(
                "INSERT INTO users (username, password_hash, salt, is_admin) VALUES (?, ?, ?, ?)",
                (username, password_hash, salt, int(is_admin)),
            )
        except sqlite3.IntegrityError as e:
            raise UsernameTakenError(username) from e
        self._conn.commit()

    def set_failed_attempts(self, username: str, failed_attempts: int, locked: bool) -> None:
        self._conn.execute(
            "UPDATE users SET failed_attempts = ?, locked = ? WHERE username = ?",
            (failed_attempts, int(locked), username),
        )
        self._conn.commit()

    def reset_failed_attempts(self, username: str) -> None:
        self.set_failed_attempts(username, 0, False)

    def set_password(self, username: str, password_hash: bytes, salt: bytes) -> bool:
        # also unlocks; admins are excluded, so this returns False for them
        cur = self._conn.execute(
            "UPDATE users SET password_hash = ?, salt = ?, locked = 0, failed_attempts = 0 "
            "WHERE username = ? AND is_admin = 0",
            (password_hash, salt, username),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def set_locked(self, username: str, locked: bool) -> bool:
        # admins are excluded, so this returns False for them
        cur = self._conn.execute(
            "UPDATE users SET locked = ?, failed_attempts = 0 WHERE username = ? AND is_admin = 0",
            (int(locked), username),
        )
        self._conn.commit()
        return cur.rowcount > 0

    @staticmethod
    def _to_stored(row: sqlite3.Row) -> StoredUser:
        return StoredUser(
            row["username"], row["password_hash"], row["salt"],
            bool(row["is_admin"]), bool(row["locked"]), row["failed_attempts"],
        )
