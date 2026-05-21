"""Pydantic-схемы для валидации данных."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal


class TaskCreate(BaseModel):
    """Схема для создания задачи."""
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: Literal["todo", "in_progress", "done"] = "todo"
    priority: int = Field(..., ge=1, le=5)


class TaskUpdateStatus(BaseModel):
    """Схема для обновления статуса задачи."""
    status: Literal["todo", "in_progress", "done"]


class TaskOut(BaseModel):
    """Схема для ответа с задачей."""
    id: int
    title: str
    description: Optional[str] = None
    status: str
    priority: int
    owner_id: int


class UserOut(BaseModel):
    """Схема для ответа с пользователем."""
    id: int
    role: str


class HealthOut(BaseModel):
    """Схема для проверки состояния."""
    status: str
    env: str


class RoomUsersOut(BaseModel):
    """Схема для списка пользователей комнаты."""
    room_id: str
    users: list[str]


class AdminStatsOut(BaseModel):
    """Схема для статистики администратора."""
    total_tasks: int
    by_status: dict