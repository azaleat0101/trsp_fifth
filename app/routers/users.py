"""Маршруты для работы с пользователями."""

from fastapi import APIRouter, Depends
from app.schemas import UserOut
from app.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Получение информации о текущем пользователе."""
    return current_user


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: int):
    """Получение информации о пользователе по ID."""
    # В тестовом приложении просто возвращаем переданный ID
    return {"id": user_id, "role": "user"}