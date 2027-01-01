import os
import sqlite3
from datetime import datetime

DB_PATH = os.getenv("STUDY_DB_PATH", "study_planner.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL,
            name TEXT NOT NULL,
            instructor TEXT DEFAULT ''
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            due_date TEXT DEFAULT '',
            priority TEXT NOT NULL DEFAULT 'medium',
            status TEXT NOT NULL DEFAULT 'todo',
            created_at TEXT NOT NULL,
            FOREIGN KEY (course_id) REFERENCES courses (id) ON DELETE CASCADE
        )
        """
    )

    # Seed initial sample data only if the database is empty
    existing = cursor.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
    if existing == 0:
        sample_courses = [
            ("IT-301", "Team Project IT", "Dr. Jakub Sitek"),
            ("CS-204", "Database Systems", "Dr. Anna Nowak"),
            ("SE-210", "Web Engineering", "Mgr. Piotr Kowalski"),
        ]
        cursor.executemany(
            "INSERT INTO courses (code, name, instructor) VALUES (?, ?, ?)",
            sample_courses,
        )

        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        sample_assignments = [
            (
                1,
                "Build FastAPI REST backend",
                "Implement CRUD endpoints for courses and assignments with SQLite.",
                "2027-01-02",
                "high",
                "done",
                now,
            ),
            (
                1,
                "Write README and architecture diagram",
                "Add setup steps, API examples, and team contribution notes.",
                "2027-01-02",
                "high",
                "in_progress",
                now,
            ),
            (
                2,
                "Review SQL foreign keys and joins",
                "Practice ON DELETE CASCADE and filtered queries.",
                "2027-01-05",
                "medium",
                "todo",
                now,
            ),
            (
                3,
                "Add responsive CSS layout",
                "Make sure the planner looks clean on desktop and mobile.",
                "2027-01-07",
                "low",
                "todo",
                now,
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO assignments
            (course_id, title, description, due_date, priority, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            sample_assignments,
        )

    conn.commit()
    conn.close()
