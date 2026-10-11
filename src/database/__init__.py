import sqlite3
from pathlib import Path

# repo-level data/ folder, next to exercise_info.json; the .db file is git-ignored
DEFAULT_DB_PATH = Path(__file__).parents[2] / "data" / "raider.db"

def connect(db_path=DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open the app database shared by auth and workouts.

    Args:
        db_path: Path of the database file, created if missing. Use ":memory:"
            for a throwaway database.
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # SQLite only enforces REFERENCES when this is on, and it's per connection
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
