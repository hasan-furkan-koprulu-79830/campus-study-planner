import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_study.db"
    monkeypatch.setattr(database, "DB_PATH", str(test_db))
    database.init_db()
    with TestClient(app) as c:
        yield c


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_course_crud(client):
    create_res = client.post(
        "/api/courses",
        json={"code": "AI-101", "name": "Intro to AI", "instructor": "Dr. Smith"},
    )
    assert create_res.status_code == 201
    course = create_res.json()
    assert course["code"] == "AI-101"

    list_res = client.get("/api/courses")
    assert list_res.status_code == 200
    assert any(c["code"] == "AI-101" for c in list_res.json())

    update_res = client.put(
        f"/api/courses/{course['id']}",
        json={"name": "Artificial Intelligence"},
    )
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Artificial Intelligence"

    del_res = client.delete(f"/api/courses/{course['id']}")
    assert del_res.status_code == 200


def test_assignment_crud_and_filter(client):
    create_res = client.post(
        "/api/assignments",
        json={
            "course_id": 1,
            "title": "Prepare demo slides",
            "description": "Cover REST API and SQLite",
            "due_date": "2027-01-03",
            "priority": "high",
            "status": "todo",
        },
    )
    assert create_res.status_code == 201
    assignment = create_res.json()

    filter_res = client.get("/api/assignments?priority=high&search=demo")
    assert filter_res.status_code == 200
    assert len(filter_res.json()) == 1

    patch_res = client.patch(
        f"/api/assignments/{assignment['id']}/status",
        json={"status": "done"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "done"

    del_res = client.delete(f"/api/assignments/{assignment['id']}")
    assert del_res.status_code == 200


def test_missing_assignment_returns_404(client):
    res = client.get("/api/assignments/99999")
    assert res.status_code == 404


def test_stats_endpoint(client):
    res = client.get("/api/stats")
    assert res.status_code == 200
    data = res.json()
    assert "total_courses" in data
    assert "total_assignments" in data
    assert "completion_rate" in data
