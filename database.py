"""
Free database layer for Student Result Prediction.
---------------------------------------------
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
from urllib.parse import unquote, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQLITE_PATH = os.path.join(BASE_DIR if os.access(BASE_DIR, os.W_OK) else "/tmp", "students.db")
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

_CREATE_SQL = """CREATE TABLE IF NOT EXISTS students (
  id bigint generated always as identity primary key,
  study_hours float, attendance float, midterm float,
  assignment float, final_marks float,
  predicted_marks float, grade text, source text
)"""


def db_kind():
    """Return 'postgres' when DATABASE_URL is set, else 'sqlite'."""
    return "postgres" if DATABASE_URL else "sqlite"


def _pg_connect():
    """Connect to Postgres (Supabase) from DATABASE_URL."""
    import psycopg2

    parsed = urlparse(DATABASE_URL)
    return psycopg2.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        dbname=(parsed.path or "/postgres").lstrip("/"),
        user=unquote(parsed.username or "postgres"),
        password=unquote(parsed.password or ""),
        sslmode="require",
        connect_timeout=5,
    )


def _sqlite_conn():
    return sqlite3.connect(SQLITE_PATH)


def init_db():
    """Create the students table if it does not exist."""
    if db_kind() == "postgres":
        try:
            conn = _pg_connect()
            try:
                conn.cursor().execute(_CREATE_SQL)
                conn.commit()
            finally:
                conn.close()
            return "postgres"
        except Exception:
            # Fall through to SQLite so a prediction never fails
            # just because the online database is unreachable.
            pass
    conn = _sqlite_conn()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS students ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " study_hours REAL, attendance REAL, midterm REAL,"
        " assignment REAL, final_marks REAL,"
        " predicted_marks REAL, grade TEXT, source TEXT)"
    )
    conn.commit()
    conn.close()
    return db_kind()


def _rows_to_tuples(rows):
    return [
        (
            float(r.get("study_hours")),
            float(r.get("attendance")),
            float(r.get("midterm")),
            float(r.get("assignment")),
            (float(r["final_marks"]) if r.get("final_marks") is not None else None),
            (float(r["predicted_marks"]) if r.get("predicted_marks") is not None else None),
            r.get("grade"),
        )
        for r in rows
    ]


def save_students(rows, source="upload"):
    """Save every row, return how many were saved."""
    if not rows:
        return 0
    values = _rows_to_tuples(rows)
    if db_kind() == "postgres":
        try:
            conn = _pg_connect()
            try:
                cur = conn.cursor()
                cur.executemany(
                    "INSERT INTO students (study_hours, attendance, midterm, "
                    "assignment, final_marks, predicted_marks, grade, source) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    [v + (source,) for v in values],
                )
                conn.commit()
                return len(values)
            finally:
                conn.close()
        except Exception:
            pass  # fall through to SQLite below
    conn = _sqlite_conn()
    conn.executemany(
        "INSERT INTO students (study_hours, attendance, midterm, "
        "assignment, final_marks, predicted_marks, grade, source) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [v + (source,) for v in values],
    )
    conn.commit()
    conn.close()
    return len(values)


def count_students():
    """Return the number of rows stored in the database."""
    if db_kind() == "postgres":
        try:
            conn = _pg_connect()
            try:
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*) FROM students")
                return int(cur.fetchone()[0])
            finally:
                conn.close()
        except Exception:
            return 0
    conn = _sqlite_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM students")
    n = cur.fetchone()[0]
    conn.close()
    return int(n)
