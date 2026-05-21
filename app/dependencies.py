"""Зависимости для FastAPI."""

from fastapi import Header, HTTPException, Depends
from typing import Optional, Dict
from app.storage import TaskStorage, storage


def get_storage() -> TaskStorage:
    """Возвращает хранилище задач."""
    return storage


def get_current_user(
    x_user_id: Optional[int] = Header(None, alias="X-User-Id"),
    x_user_role: Optional[str] = Header("user", alias="X-User-Role")
) -> Dict:
    """
    Получает текущего пользователя из заголовков.
    
    Возвращает 401 если X-User-Id отсутствует или некорректен.
    """
    if x_user_id is None:
        raise HTTPException(
            status_code=401,
            detail="X-User-Id header is required"
        )
    
    if x_user_role not in ("user", "admin"):
        x_user_role = "user"
    
    return {"id": x_user_id, "role": x_user_role}


def require_admin(current_user: Dict = Depends(get_current_user)) -> Dict:
    """
    Проверяет, что пользователь имеет роль admin.
    
    Возвращает 403 если роль не admin.
    """
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return current_user