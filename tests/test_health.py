"""Тесты для проверки состояния приложения."""

from fastapi.testclient import TestClient
from app.main import app


def test_health_endpoint():
    """Проверка маршрута /health."""
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "env" in data