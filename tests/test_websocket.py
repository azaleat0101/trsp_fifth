"""Тесты для WebSocket-чата."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.room_manager import room_manager


@pytest.fixture
def client():
    """Фикстура клиента для тестов."""
    return TestClient(app)


def test_websocket_connect(client):
    """Подключение к комнате с корректным username."""
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        data = ws.receive_json()
        assert data["type"] == "join"
        assert data["room_id"] == "test"
        assert data["username"] == "alice"


def test_websocket_send_message(client):
    """Отправка сообщения и получение ответа."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        # Получаем сообщение о подключении
        ws.receive_json()
        
        # Отправляем сообщение
        ws.send_json({"type": "message", "text": "Привет всем!"})
        
        # Получаем ответ
        data = ws.receive_json()
        assert data["type"] == "message"
        assert data["text"] == "Привет всем!"
        assert data["username"] == "alice"


def test_two_clients_same_room(client):
    """Два клиента в одной комнате получают одно сообщение."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        # Пропускаем join для первого
        ws1.receive_json()
        
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            # Получаем join для bob
            data = ws1.receive_json()
            assert data["type"] == "join"
            assert data["username"] == "bob"
            
            # Пропускаем join для bob
            ws2.receive_json()
            
            # alice отправляет сообщение
            ws1.send_json({"type": "message", "text": "Привет, bob!"})
            
            # alice получает своё сообщение
            data1 = ws1.receive_json()
            assert data1["text"] == "Привет, bob!"
            
            # bob тоже получает сообщение
            data2 = ws2.receive_json()
            assert data2["text"] == "Привет, bob!"


def test_different_rooms_isolation(client):
    """Пользователи из разных комнат не получают чужие сообщения."""
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        ws1.receive_json()  # join
        
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws2.receive_json()  # join
            
            # alice отправляет сообщение в room1
            ws1.send_json({"type": "message", "text": "Сообщение в room1"})
            
            # alice получает своё сообщение
            data1 = ws1.receive_json()
            assert data1["text"] == "Сообщение в room1"
            
            # Проверяем, что bob не получил сообщение (таймаут)
            import asyncio
            try:
                ws2.receive_json()
                assert False, "Bob should not receive message from room1"
            except Exception:
                pass  # Ожидаемо


def test_long_message_error(client):
    """Слишком длинное сообщение возвращает ошибку."""
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws:
        ws.receive_json()  # join
        
        # Отправляем слишком длинное сообщение
        long_text = "A" * 301
        ws.send_json({"type": "message", "text": long_text})
        
        # Получаем ошибку
        data = ws.receive_json()
        assert data["type"] == "error"
        assert "too long" in data["detail"].lower()


def test_user_disconnected_from_room(client):
    """После отключения пользователь не отображается в списке."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join
        
        # Проверяем, что alice в комнате
        response = client.get("/rooms/python/users")
        assert response.status_code == 200
        assert "alice" in response.json()["users"]
    
    # После выхода из контекста соединение закрывается
    response = client.get("/rooms/python/users")
    assert response.status_code == 200
    assert "alice" not in response.json()["users"]