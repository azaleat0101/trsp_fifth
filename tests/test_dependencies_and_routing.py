"""Тесты для зависимостей и расширенной маршрутизации."""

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


def test_get_current_user(client):
    """/users/me возвращает текущего пользователя."""
    response = client.get(
        "/users/me",
        headers={"X-User-Id": "10", "X-User-Role": "user"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 10
    assert data["role"] == "user"


def test_no_user_id_returns_401(client):
    """Пользователь без заголовка X-User-Id получает 401."""
    response = client.get("/users/me")
    assert response.status_code == 401


def test_user_access_admin_stats_returns_403(client):
    """Обычный пользователь получает 403 при обращении к /admin/stats."""
    response = client.get(
        "/admin/stats",
        headers={"X-User-Id": "10", "X-User-Role": "user"}
    )
    assert response.status_code == 403


def test_admin_access_stats(client):
    """Администратор получает статистику."""
    # Создаем несколько задач
    client.post(
        "/tasks",
        json={"title": "Задача 1", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    client.post(
        "/tasks",
        json={"title": "Задача 2", "status": "done", "priority": 1},
        headers={"X-User-Id": "20"}
    )
    
    response = client.get(
        "/admin/stats",
        headers={"X-User-Id": "1", "X-User-Role": "admin"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_other_task(client):
    """Обычный пользователь не может удалить чужую задачу."""
    # Создаем задачу от пользователя 20
    client.post(
        "/tasks",
        json={"title": "Задача пользователя 20", "priority": 1},
        headers={"X-User-Id": "20"}
    )
    
    # Пользователь 10 пытается удалить
    response = client.delete("/tasks/1", headers={"X-User-Id": "10"})
    assert response.status_code == 404


def test_admin_can_delete_any_task(client):
    """Администратор может удалить любую задачу."""
    # Создаем задачу от пользователя 10
    client.post(
        "/tasks",
        json={"title": "Задача для удаления", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    
    # Администратор удаляет задачу
    response = client.delete(
        "/admin/tasks/1",
        headers={"X-User-Id": "1", "X-User-Role": "admin"}
    )
    assert response.status_code == 204


def test_swagger_tags(client):
    """Проверка, что маршруты сгруппированы по тегам."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    
    # Проверяем наличие тегов
    tags_in_paths = set()
    for path in paths.values():
        for method in path.values():
            if "tags" in method:
                tags_in_paths.update(method["tags"])
    
    assert "tasks" in tags_in_paths
    assert "users" in tags_in_paths
    assert "admin" in tags_in_paths