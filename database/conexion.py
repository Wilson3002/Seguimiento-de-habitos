from pathlib import Path
import sqlite3
from contextlib import contextmanager

from time_utils import local_today


class Database:
    """Creates and manages the local HabitTrack SQLite database."""

    def __init__(self, path=None):
        self.path = Path(path) if path else Path(__file__).resolve().parent.parent / "habittrack.db"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self):
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS Users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL COLLATE NOCASE,
                    password TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS UserPreferences (
                    userId INTEGER PRIMARY KEY REFERENCES Users(id) ON DELETE CASCADE,
                    theme TEXT NOT NULL DEFAULT 'light' CHECK(theme IN ('light', 'dark'))
                );
                CREATE TABLE IF NOT EXISTS Habits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    userId INTEGER NOT NULL REFERENCES Users(id) ON DELETE CASCADE,
                    name TEXT NOT NULL,
                    goalType TEXT NOT NULL,
                    target REAL NOT NULL CHECK(target > 0),
                    custom_unit TEXT NOT NULL DEFAULT '',
                    created_at TEXT,
                    deleted_at TEXT
                );
                CREATE TABLE IF NOT EXISTS HabitLogs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    habitId INTEGER NOT NULL REFERENCES Habits(id) ON DELETE CASCADE,
                    date TEXT NOT NULL,
                    value REAL NOT NULL CHECK(value >= 0),
                    target_snapshot REAL NOT NULL,
                    goal_type_snapshot TEXT NOT NULL,
                    name_snapshot TEXT NOT NULL,
                    unit_snapshot TEXT NOT NULL DEFAULT '',
                    UNIQUE(habitId, date)
                );
                CREATE INDEX IF NOT EXISTS idx_logs_date ON HabitLogs(date);
            """)
            habit_columns = {row["name"] for row in db.execute("PRAGMA table_info(Habits)")}
            if "created_at" not in habit_columns:
                db.execute("ALTER TABLE Habits ADD COLUMN created_at TEXT")
            if "deleted_at" not in habit_columns:
                db.execute("ALTER TABLE Habits ADD COLUMN deleted_at TEXT")
            db.execute("""UPDATE Habits SET created_at = COALESCE(
                    (SELECT MIN(HabitLogs.date) FROM HabitLogs WHERE HabitLogs.habitId = Habits.id),
                    ?)
                WHERE created_at IS NULL OR created_at = ''""", (local_today().isoformat(),))
            db.execute("INSERT OR IGNORE INTO UserPreferences(userId, theme) SELECT id, 'light' FROM Users")

    def seed_default_user(self, username, password_hash):
        with self.connect() as db:
            if db.execute("SELECT 1 FROM Users LIMIT 1").fetchone() is None:
                db.execute("INSERT INTO Users(username, password) VALUES(?, ?)", (username, password_hash))
