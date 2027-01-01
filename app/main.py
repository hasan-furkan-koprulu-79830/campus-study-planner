from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import get_connection, init_db
from app.models import (
    AssignmentCreate,
    AssignmentUpdate,
    CourseCreate,
    CourseUpdate,
    StatusUpdate,
)

STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Campus Study Planner API",
    description="Simple REST API for managing university courses and study assignments.",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "campus-study-planner"}


# -------------------- Courses --------------------


@app.get("/api/courses")
def list_courses():
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT c.id, c.code, c.name, c.instructor,
               COUNT(a.id) AS assignment_count
        FROM courses c
        LEFT JOIN assignments a ON a.course_id = c.id
        GROUP BY c.id
        ORDER BY c.id ASC
        """
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/courses", status_code=201)
def create_course(course: CourseCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO courses (code, name, instructor) VALUES (?, ?, ?)",
        (course.code.strip(), course.name.strip(), course.instructor.strip()),
    )
    course_id = cursor.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
    conn.close()
    return dict(row)


@app.put("/api/courses/{course_id}")
def update_course(course_id: int, course: CourseUpdate):
    conn = get_connection()
    existing = conn.execute(
        "SELECT * FROM courses WHERE id = ?", (course_id,)
    ).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Course not found")

    code = course.code.strip() if course.code is not None else existing["code"]
    name = course.name.strip() if course.name is not None else existing["name"]
    instructor = (
        course.instructor.strip()
        if course.instructor is not None
        else existing["instructor"]
    )

    conn.execute(
        "UPDATE courses SET code = ?, name = ?, instructor = ? WHERE id = ?",
        (code, name, instructor, course_id),
    )
    conn.commit()
    updated = conn.execute(
        "SELECT * FROM courses WHERE id = ?", (course_id,)
    ).fetchone()
    conn.close()
    return dict(updated)


@app.delete("/api/courses/{course_id}")
def delete_course(course_id: int):
    conn = get_connection()
    existing = conn.execute(
        "SELECT * FROM courses WHERE id = ?", (course_id,)
    ).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Course not found")

    conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    conn.close()
    return {"message": "Course deleted", "id": course_id}


# -------------------- Assignments --------------------


@app.get("/api/assignments")
def list_assignments(
    course_id: Optional[int] = Query(default=None),
    status: Optional[str] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
):
    query = """
        SELECT a.*, c.code AS course_code, c.name AS course_name
        FROM assignments a
        JOIN courses c ON c.id = a.course_id
        WHERE 1=1
    """
    params = []

    if course_id is not None:
        query += " AND a.course_id = ?"
        params.append(course_id)
    if status:
        query += " AND a.status = ?"
        params.append(status)
    if priority:
        query += " AND a.priority = ?"
        params.append(priority)
    if search:
        query += " AND (a.title LIKE ? OR a.description LIKE ?)"
        term = f"%{search.strip()}%"
        params.extend([term, term])

    query += " ORDER BY CASE a.status WHEN 'todo' THEN 1 WHEN 'in_progress' THEN 2 ELSE 3 END, a.due_date ASC, a.id DESC"

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/api/assignments/{assignment_id}")
def get_assignment(assignment_id: int):
    conn = get_connection()
    row = conn.execute(
        """
        SELECT a.*, c.code AS course_code, c.name AS course_name
        FROM assignments a
        JOIN courses c ON c.id = a.course_id
        WHERE a.id = ?
        """,
        (assignment_id,),
    ).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return dict(row)


@app.post("/api/assignments", status_code=201)
def create_assignment(item: AssignmentCreate):
    conn = get_connection()
    course = conn.execute(
        "SELECT id FROM courses WHERE id = ?", (item.course_id,)
    ).fetchone()
    if not course:
        conn.close()
        raise HTTPException(status_code=404, detail="Course not found")

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO assignments
        (course_id, title, description, due_date, priority, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            item.course_id,
            item.title.strip(),
            item.description.strip(),
            item.due_date.strip(),
            item.priority,
            item.status,
            now,
        ),
    )
    new_id = cursor.lastrowid
    conn.commit()
    row = conn.execute(
        """
        SELECT a.*, c.code AS course_code, c.name AS course_name
        FROM assignments a
        JOIN courses c ON c.id = a.course_id
        WHERE a.id = ?
        """,
        (new_id,),
    ).fetchone()
    conn.close()
    return dict(row)


@app.put("/api/assignments/{assignment_id}")
def update_assignment(assignment_id: int, item: AssignmentUpdate):
    conn = get_connection()
    existing = conn.execute(
        "SELECT * FROM assignments WHERE id = ?", (assignment_id,)
    ).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Assignment not found")

    course_id = item.course_id if item.course_id is not None else existing["course_id"]
    course = conn.execute(
        "SELECT id FROM courses WHERE id = ?", (course_id,)
    ).fetchone()
    if not course:
        conn.close()
        raise HTTPException(status_code=404, detail="Course not found")

    title = item.title.strip() if item.title is not None else existing["title"]
    description = (
        item.description.strip()
        if item.description is not None
        else existing["description"]
    )
    due_date = (
        item.due_date.strip() if item.due_date is not None else existing["due_date"]
    )
    priority = item.priority if item.priority is not None else existing["priority"]
    status = item.status if item.status is not None else existing["status"]

    conn.execute(
        """
        UPDATE assignments
        SET course_id = ?, title = ?, description = ?, due_date = ?, priority = ?, status = ?
        WHERE id = ?
        """,
        (course_id, title, description, due_date, priority, status, assignment_id),
    )
    conn.commit()
    row = conn.execute(
        """
        SELECT a.*, c.code AS course_code, c.name AS course_name
        FROM assignments a
        JOIN courses c ON c.id = a.course_id
        WHERE a.id = ?
        """,
        (assignment_id,),
    ).fetchone()
    conn.close()
    return dict(row)


@app.patch("/api/assignments/{assignment_id}/status")
def update_assignment_status(assignment_id: int, body: StatusUpdate):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM assignments WHERE id = ?", (assignment_id,)
    ).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Assignment not found")

    conn.execute(
        "UPDATE assignments SET status = ? WHERE id = ?", (body.status, assignment_id)
    )
    conn.commit()
    conn.close()
    return {"id": assignment_id, "status": body.status}


@app.delete("/api/assignments/{assignment_id}")
def delete_assignment(assignment_id: int):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM assignments WHERE id = ?", (assignment_id,)
    ).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Assignment not found")

    conn.execute("DELETE FROM assignments WHERE id = ?", (assignment_id,))
    conn.commit()
    conn.close()
    return {"message": "Assignment deleted", "id": assignment_id}


# -------------------- Stats --------------------


@app.get("/api/stats")
def get_stats():
    conn = get_connection()
    total_courses = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
    total_assignments = conn.execute("SELECT COUNT(*) FROM assignments").fetchone()[0]
    todo_count = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE status = 'todo'"
    ).fetchone()[0]
    in_progress_count = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE status = 'in_progress'"
    ).fetchone()[0]
    done_count = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE status = 'done'"
    ).fetchone()[0]
    conn.close()

    completion_rate = (
        round((done_count / total_assignments) * 100, 1)
        if total_assignments > 0
        else 0.0
    )

    return {
        "total_courses": total_courses,
        "total_assignments": total_assignments,
        "todo": todo_count,
        "in_progress": in_progress_count,
        "done": done_count,
        "completion_rate": completion_rate,
    }
