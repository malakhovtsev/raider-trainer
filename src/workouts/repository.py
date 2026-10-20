import sqlite3
from dataclasses import dataclass

from database import DEFAULT_DB_PATH, connect

class UnknownUserError(Exception):
    pass

@dataclass(frozen=True)
class StoredWorkout:
    id: int
    username: str
    completed_at: str
    report: str

class WorkoutRepository:
    """SQLite storage for finished workouts. All SQL lives here.

    Shares the database file with auth: workouts live in their own table and each
    row points at an account in the users table.
    """

    def __init__(self, db_path=DEFAULT_DB_PATH):
        """
        Args:
            db_path: Path of the database file. Defaults to data/raider.db at the repo
                root. The users table must exist in it, so create the AuthService first.
        """
        self._conn = connect(db_path)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS workouts (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                username     TEXT NOT NULL REFERENCES users(username) ON DELETE CASCADE,
                completed_at TEXT NOT NULL,
                report       TEXT NOT NULL
            )
            """
        )
        self._conn.execute(
            "CREATE INDEX IF NOT EXISTS workouts_by_username ON workouts (username)"
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def add(self, username: str, completed_at: str, report: str) -> int:
        try:
            cur = self._conn.execute(
                "INSERT INTO workouts (username, completed_at, report) VALUES (?, ?, ?)",
                (username, completed_at, report),
            )
        except sqlite3.IntegrityError as e:
            raise UnknownUserError(username) from e
        self._conn.commit()
        return cur.lastrowid

    def list_for_user(self, username: str) -> list[StoredWorkout]:
        rows = self._conn.execute(
            "SELECT * FROM workouts WHERE username = ? ORDER BY completed_at DESC, id DESC",
            (username,),
        ).fetchall()
        return [StoredWorkout(r["id"], r["username"], r["completed_at"], r["report"]) for r in rows]

    def delete(self, username: str, workout_id: int) -> bool:
        # scoped by username so one user can't delete another's workout
        cur = self._conn.execute(
            "DELETE FROM workouts WHERE id = ? AND username = ?", (workout_id, username)
        )
        self._conn.commit()
        return cur.rowcount > 0
