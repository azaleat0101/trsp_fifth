"""Маршруты для работы с задачами."""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.schemas import TaskCreate, TaskUpdateStatus, TaskOut
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
async def create_task(
    task_data: TaskCreate,
    current_user: dict = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage)
):
    """Создание новой задачи."""
    task = task_storage.create({
        "title": task_data.title,
        "description": task_data.description,
        "status": task_data.status,
        "priority": task_data.priority,
        "owner_id": current_user["id"]
    })
    return task


@router.get("", response_model=list[TaskOut])
async def get_tasks(
    status: Optional[str] = Query(None),
    min_priority: Optional[int] = Query(None, ge=1, le=5),
    current_user: dict = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage)
):
    """Получение списка задач текущего пользователя с фильтрацией."""
    tasks = task_storage.get_all(
        owner_id=current_user["id"],
        status=status,
        min_priority=min_priority
    )
    return tasks


@router.get("/{task_id}", response_model=TaskOut)
async def get_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage)
):
    """Получение задачи по ID."""
    task = task_storage.get_by_id(task_id)
    if not task or task["owner_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskOut)
async def update_task_status(
    task_id: int,
    status_data: TaskUpdateStatus,
    current_user: dict = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage)
):
    """Изменение статуса задачи."""
    task = task_storage.get_by_id(task_id)
    if not task or task["owner_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    
    updated_task = task_storage.update_status(task_id, status_data.status)
    return updated_task


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user),
    task_storage: TaskStorage = Depends(get_storage)
):
    """Удаление задачи."""
    task = task_storage.get_by_id(task_id)
    if not task or task["owner_id"] != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_storage.delete(task_id)