"""
Free database layer.
------------------
Default: SQLite file students.db (free, no server, holds far over 1 GB).
Online: set DATABASE_URL to a free Postgres URL (Supabase free 500 MB
or Neon free tier). The same functions then write to Postgres.
If Postgres cannot be reached, the app falls back to SQLite in /tmp
on Vercel (read-only project folder) or students.db locally.
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

try:
    SQLITE_PATH = os.path.join("/tmp", "students.db") if not os.access(BASE_DIR, os.W_OK) else os.path.join(BASE_DIR, "students.db")
except Exception:
    SQLITE_PATH = os.path.join(BASE_DIR, "students.db")


def db_kind():
    return "postgres" if DATABASE_URL else "sqlite"


def _pg_conn():
    import psycopg2
    return psycopg2.connect(DATABASE_URL)


def init_db():
    if db_kind() == "postgres":
        try:
            conn = _pg_conn()
            cur = conn.cursor()
            cur.execute(
                """CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    study_hours REAL, attendance REAL, presentation REAL,
                    assignment REAL, midterm REAL, quiz REAL,
                    final_marks REAL, predicted_marks REAL,
                    grade TEXT, source TEXT)"""
            )
            conn.commit()
            cur.close()
            conn.close()
        except Exception:
            pass
        return "postgres"
    conn = sqlite3.connect(SQLITE_PATH)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            study_hours REAL, attendance REAL, presentation REAL,
            assignment REAL, midterm REAL, quiz REAL,
            final_marks REAL, predicted_marks REAL,
            grade TEXT, source TEXT)"""
    )
    conn.commit()
    conn.close()
    return "sqlite"


def save_students(rows, source="upload"):
    """Save rows. Postgres first when DATABASE_URL is set, else SQLite."""
    if db_kind() == "postgres":
        try:
            conn = _pg_conn()
            cur = conn.cursor()
            for r in rows:
                cur.execute(
                    "INSERT INTO students (study_hours, attendance, presentation,"
                    " assignment, midterm, quiz, final_marks, predicted_marks, grade, source)"
                    " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (r.get("study_hours"), r.get("attendance"), r.get("presentation"),
                     r.get("assignment"), r.get("midterm"), r.get("quiz"),
                     r.get("final_marks"), r.get("predicted_marks"), r.get("grade"), source),
                )
            conn.commit()
            saved = len(rows)
            cur.close()
            conn.close()
            return saved
        except Exception:
            pass  # fall through to SQLite so the demo never fails
    init_db()
    conn = sqlite3.connect(SQLITE_PATH)
    saved = 0
    for r in rows:
        conn.execute(
            "INSERT INTO students (study_hours, attendance, presentation,"
            " assignment, midterm, quiz, final_marks, predicted_marks, grade, source)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (r.get("study_hours"), r.get("attendance"), r.get("presentation"),
             r.get("assignment"), r.get("midterm"), r.get("quiz"),
             r.get("final_marks"), r.get("predicted_marks"), r.get("grade"), source),
        )
        saved += 1
    conn.commit()
    conn.close()
    return saved


def count_students():
    if db_kind() == "postgres":
        try:
            conn = _pg_conn()
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM students")
            n = cur.fetchone()[0]
            cur.close()
            conn.close()
            return n
        except Exception:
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
