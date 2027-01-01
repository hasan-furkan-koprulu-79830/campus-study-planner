# Campus Study Planner

A lightweight web application for university students to organize their courses, track assignments and deadlines, and monitor study progress.

Built for the **Team Project – IT** semester project using **Python (FastAPI)**, **SQLite**, and plain **HTML/CSS/JavaScript**.

---

## Team Members & Contributions

| Student | Student ID | GitHub Account | Contributions |
|---|---|---|---|
| **Hasan Furkan Köprülü** | `79830` | `hasan-furkan-koprulu-79830` | Repository setup, SQLite database schema & initial data seeding (`app/database.py`), Pydantic validation models (`app/models.py`), Courses & Statistics REST endpoints, and project documentation. |
| **Berkay Boyar** | `79881` | `berkay-boyar-79881` | Assignments CRUD & filtering REST endpoints (`app/main.py`), responsive frontend web interface (`app/static/`), and automated API tests (`tests/test_api.py`). |

---

## Features

- **Course Management:** Add, list, and delete university courses with course code, name, and instructor.
- **Assignment Tracking:** Create, edit, and delete assignments linked to a specific course, with due dates, priority levels (`low`, `medium`, `high`), and statuses (`todo`, `in_progress`, `done`).
- **Quick Status Updates:** Change an assignment's status directly from the list.
- **Filtering & Search:** Filter assignments by course, status, priority, or keyword search.
- **Progress Summary:** Live dashboard counters showing total courses, total assignments, active tasks, and completion percentage.
- **Interactive API Docs:** Built-in Swagger UI available at `/docs`.

---

## Architecture

The application follows a simple client-server architecture where FastAPI serves both the static frontend and the JSON REST API backed by a local SQLite database.

```mermaid
flowchart LR
    Browser["Web Browser (HTML / CSS / JS)"] -->|HTTP / JSON fetch| API["FastAPI Backend (app/main.py)"]
    API -->|Pydantic validation| Models["Schemas (app/models.py)"]
    API -->|SQL queries| DB[("SQLite Database (study_planner.db)")]
```

### Database Schema

1. **`courses` table**
   - `id` (`INTEGER`, Primary Key, Autoincrement)
   - `code` (`TEXT`, Not Null)
   - `name` (`TEXT`, Not Null)
   - `instructor` (`TEXT`)

2. **`assignments` table**
   - `id` (`INTEGER`, Primary Key, Autoincrement)
   - `course_id` (`INTEGER`, Foreign Key → `courses.id` with `ON DELETE CASCADE`)
   - `title` (`TEXT`, Not Null)
   - `description` (`TEXT`)
   - `due_date` (`TEXT`)
   - `priority` (`TEXT`, `low` | `medium` | `high`)
   - `status` (`TEXT`, `todo` | `in_progress` | `done`)
   - `created_at` (`TEXT`, Not Null)

---

## Setup & Running Locally

### Prerequisites
- Python 3.9+

### Installation & Start

```bash
# 1. Clone the repository
git clone https://github.com/hasan-furkan-koprulu-79830/campus-study-planner.git
cd campus-study-planner

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
uvicorn app.main:app --reload
```

Open your browser at:
- **Web Application:** http://127.0.0.1:8000
- **Swagger API Docs:** http://127.0.0.1:8000/docs

*(Note: On first startup, `study_planner.db` is created automatically with sample courses and assignments so you can test the app immediately.)*

### Running Tests

```bash
python -m pytest -v
```

---

## REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/courses` | List all courses with assignment counts |
| `POST` | `/api/courses` | Create a new course |
| `PUT` | `/api/courses/{id}` | Update a course |
| `DELETE` | `/api/courses/{id}` | Delete a course and its assignments |
| `GET` | `/api/assignments` | List assignments (supports `course_id`, `status`, `priority`, `search`) |
| `GET` | `/api/assignments/{id}` | Get a single assignment |
| `POST` | `/api/assignments` | Create a new assignment |
| `PUT` | `/api/assignments/{id}` | Update an assignment |
| `PATCH` | `/api/assignments/{id}/status` | Update assignment status |
| `DELETE` | `/api/assignments/{id}` | Delete an assignment |
| `GET` | `/api/stats` | Get overall course and assignment statistics |

### Example Requests

**Create a course:**
```bash
curl -X POST http://127.0.0.1:8000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"code": "CS-305", "name": "Software Engineering", "instructor": "Dr. Kowalski"}'
```

**Response (`201 Created`):**
```json
{
  "id": 4,
  "code": "CS-305",
  "name": "Software Engineering",
  "instructor": "Dr. Kowalski"
}
```

**Filter assignments by priority:**
```bash
curl "http://127.0.0.1:8000/api/assignments?priority=high"
```

---

## Screenshots

### Main Dashboard
![Campus Study Planner Dashboard](docs/screenshots/dashboard.png)

### Swagger API Documentation (`/docs`)
![Swagger API Documentation](docs/screenshots/swagger-docs.png)
