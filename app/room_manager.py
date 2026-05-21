"""Менеджер WebSocket-комнат."""

from typing import Dict, List, Set
from fastapi import WebSocket
from threading import Lock


class RoomManager:
    """Управление WebSocket-комнатами и подключениями."""

    def __init__(self):
        # room_id -> set of (username, websocket)
        self._rooms: Dict[str, Set[tuple]] = {}
        # room_id -> set of usernames
        self._users: Dict[str, Set[str]] = {}
        self._lock = Lock()

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        """Подключение пользователя к комнате."""
        await websocket.accept()
        
        with self._lock:
            if room_id not in self._rooms:
                self._rooms[room_id] = set()
                self._users[room_id] = set()
            
            self._rooms[room_id].add((username, websocket))
            self._users[room_id].add(username)
        
        # Оповещаем всех о подключении
        await self.broadcast(room_id, {
            "type": "join",
            "room_id": room_id,
            "username": username
        })

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        """Отключение пользователя от комнаты."""
        with self._lock:
            if room_id in self._rooms:
                self._rooms[room_id].discard((username, websocket))
                # Проверяем, есть ли ещё пользователи с таким именем
                still_connected = any(u == username for u, _ in self._rooms[room_id])
                if not still_connected:
                    self._users[room_id].discard(username)
                
                # Если комната пуста, удаляем её
                if not self._rooms[room_id]:
                    del self._rooms[room_id]
                    del self._users[room_id]
        
        # Оповещаем всех об отключении
        await self.broadcast(room_id, {
            "type": "leave",
            "room_id": room_id,
            "username": username
        })

    async def broadcast(self, room_id: str, payload: dict):
        """Рассылка сообщения всем пользователям комнаты."""
        if room_id not in self._rooms:
            return
        
        disconnected = set()
        for username, ws in self._rooms[room_id]:
            try:
                await ws.send_json(payload)
            except Exception:
                disconnected.add((username, ws))
        
        # Удаляем отключившихся
        if disconnected:
            with self._lock:
                self._rooms[room_id] -= disconnected

    def get_users(self, room_id: str) -> List[str]:
        """Получение списка пользователей комнаты."""
        return list(self._users.get(room_id, set()))


# Глобальный экземпляр менеджера комнат
room_manager = RoomManager()