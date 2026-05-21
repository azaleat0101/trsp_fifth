"""Интеграционные тесты для API задач."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    """Фикстура клиента для тестов."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage():
    """Очистка хранилища перед каждым тестом."""
    storage.clear()
    yield


def test_create_task_success(client):
    """Успешное создание задачи."""
    response = client.post(
        "/tasks",
        json={
            "title": "Подготовить тесты",
            "description": "Написать интеграционные тесты",
            "status": "todo",
            "priority": 4
        },
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Подготовить тесты"
    assert data["status"] == "todo"
    assert data["priority"] == 4
    assert data["owner_id"] == 10
    assert data["id"] == 1


def test_create_task_short_title(client):
    """Ошибка 422 при коротком title."""
    response = client.post(
        "/tasks",
        json={
            "title": "ab",  # Меньше 3 символов
            "priority": 1
        },
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 422


def test_create_task_no_user_id(client):
    """Ошибка 401 при отсутствии заголовка X-User-Id."""
    response = client.post(
        "/tasks",
        json={
            "title": "Тестовая задача",
            "priority": 1
        }
    )
    assert response.status_code == 401
    assert "X-User-Id" in response.json()["detail"]


def test_user_sees_only_own_tasks(client):
    """Пользователь видит только свои задачи."""
    # Создаем задачу для пользователя 10
    client.post(
        "/tasks",
        json={"title": "Задача пользователя 10", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    
    # Создаем задачу для пользователя 20
    client.post(
        "/tasks",
        json={"title": "Задача пользователя 20", "priority": 1},
        headers={"X-User-Id": "20"}
    )
    
    # Проверяем, что пользователь 10 видит только свою задачу
    response = client.get("/tasks", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Задача пользователя 10"


def test_filter_tasks_by_status(client):
    """Фильтрация задач по статусу."""
    # Создаем задачи с разными статусами
    client.post(
        "/tasks",
        json={"title": "Задача todo", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    client.post(
        "/tasks",
        json={"title": "Задача done", "status": "done", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    
    response = client.get(
        "/tasks",
        params={"status": "done"},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["status"] == "done"


def test_filter_tasks_by_priority(client):
    """Фильтрация задач по минимальному приоритету."""
    client.post(
        "/tasks",
        json={"title": "Задача приоритет 2", "priority": 2},
        headers={"X-User-Id": "10"}
    )
    client.post(
        "/tasks",
        json={"title": "Задача приоритет 4", "priority": 4},
        headers={"X-User-Id": "10"}
    )
    
    response = client.get(
        "/tasks",
        params={"min_priority": 3},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == 4


def test_update_task_status(client):
    """Успешное изменение статуса задачи."""
    client.post(
        "/tasks",
        json={"title": "Задача для обновления", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    
    response = client.patch(
        "/tasks/1/status",
        json={"status": "done"},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_other_user_task_returns_404(client):
    """Ошибка 404 при обращении к чужой задаче."""
    client.post(
        "/tasks",
        json={"title": "Чужая задача", "priority": 1},
        headers={"X-User-Id": "20"}
    )
    
    response = client.get("/tasks/1", headers={"X-User-Id": "10"})
    assert response.status_code == 404


def test_delete_task_success(client):
    """Успешное удаление задачи."""
    client.post(
        "/tasks",
        json={"title": "Задача для удаления", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    
    response = client.delete("/tasks/1", headers={"X-User-Id": "10"})
    assert response.status_code == 204
    
    # Проверяем, что задача действительно удалена
    response = client.get("/tasks/1", headers={"X-User-Id": "10"})
    assert response.status_code == 404