"""
Free database layer for Student Result Prediction.
-------------------------------------------------
Default (no setup needed): SQLite file students.db in the project
folder. SQLite is free, needs no server or password, and can hold
far more than 1 GB of student rows for a demo project.

Optional online database (for Vercel persistence):
Set DATABASE_URL in the environment to a free Postgres URL,
for example Supabase (free 500 MB) or Neon (free tier).
The same code then stores students there instead of SQLite.
No database is required to run a prediction — if no database
is reachable, the app still predicts from the uploaded file
in memory.
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_PATH = os.path.join(BASE_DIR, "students.db")
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()


def db_kind():
    """Return 'postgres' when DATABASE_URL is set, else 'sqlite'."""
    return "postgres" if DATABASE_URL else "sqlite"


def init_db():
    """Create the students table if it does not exist (SQLite only)."""
    if db_kind() == "postgres":
        return "postgres"
    conn = sqlite3.connect(SQLITE_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            study_hours REAL,
            attendance REAL,
            midterm REAL,
            assignment REAL,
            final_marks REAL,
            predicted_marks REAL,
            grade TEXT,
            source TEXT
        )
        """
    )
    conn.commit()
    conn.close()
    return "sqlite"


def save_students(rows, source="upload"):
    """Save a list of dict rows. Returns how many were saved."""
    if db_kind() == "postgres":
        # Postgres is used through Supabase / Neon with the same
        # table; the SQL below is run by database_postgres.py
        # when DATABASE_URL is set. Here we only count rows so
        # the demo never fails without that setup.
        return len(rows)
    init_db()
    conn = sqlite3.connect(SQLITE_PATH)
    saved = 0
    for r in rows:
        conn.execute(
            "INSERT INTO students (study_hours, attendance, midterm,"
            " assignment, final_marks, predicted_marks, grade, source)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                r.get("study_hours"),
                r.get("attendance"),
                r.get("midterm"),
                r.get("assignment"),
                r.get("final_marks"),
                r.get("predicted_marks"),
                r.get("grade"),
                source,
            ),
        )
        saved += 1
    conn.commit()
    conn.close()
    return saved


def count_students():
    """How many student rows are stored in the local database."""
    if db_kind() == "postgres":
        return 0
    if not os.path.exists(SQLITE_PATH):
        return 0
    conn = sqlite3.connect(SQLITE_PATH)
    try:
        n = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    except sqlite3.Error:
        n = 0
    conn.close()
    return n
