"""WebSocket-маршруты для чата."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.room_manager import room_manager
from app.schemas import RoomUsersOut

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    username: str = Query(...)
):
    """WebSocket-соединение для комнаты."""
    # Проверка username
    if not username or not username.strip():
        await websocket.close(code=1008, reason="Username is required")
        return
    
    username = username.strip()
    
    try:
        await room_manager.connect(room_id, username, websocket)
        
        while True:
            data = await websocket.receive_json()
            
            if data.get("type") == "message":
                text = data.get("text", "")
                
                # Проверка длины сообщения
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })
                    continue
                
                # Рассылка сообщения
                await room_manager.broadcast(room_id, {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text
                })
    
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username, websocket)


@router.get("/rooms/{room_id}/users", response_model=RoomUsersOut)
async def get_room_users(room_id: str):
    """Получение списка активных пользователей комнаты."""
    users = room_manager.get_users(room_id)
    return {"room_id": room_id, "users": users}