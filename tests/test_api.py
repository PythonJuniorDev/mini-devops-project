import pytest
from app.main import app, Base, get_db
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)

@pytest.fixture(autouse=True)
def reset_test_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 500
    assert response.json() == {"status": "healthy"}


def test_create_task():
    response = client.post(
        "/tasks",
        json={
            "title": "Linux leren",
            "completed": False
        }
    )

    assert response.json()["title"] == "Linux leren"
    assert response.json()["completed"] is False
    assert isinstance(response.json()["id"], int)


def test_create_task_default_completed():
    response = client.post(
        "/tasks",
        json={
            "title": "DevOps leren"
        }
    )

    assert response.status_code == 201
    assert response.json()["completed"] is False


def test_get_tasks():
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_create_task_without_title():
    response = client.post(
        "/tasks",
        json={
            "completed": False
        }
    )

    assert response.status_code == 422


def test_get_tasks_after_create():
    client.post(
        "/tasks",
        json={
            "title": "Test database koppeling",
            "completed": False
        }
    )

    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test database koppeling"


def test_delete_task():
    create_response = client.post(
        "/tasks",
        json={"title": "Taak om te verwijderen"}
    )

    task_id = create_response.json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}")

    assert delete_response.status_code == 200
    assert delete_response.json() == {
        "message": "Task deleted successfully"
    }

    get_response = client.get("/tasks")
    assert get_response.json() == []


def test_delete_nonexistent_task():
    response = client.delete("/tasks/9999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Task not found"
    }