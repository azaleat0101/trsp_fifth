"""Маршруты для администратора."""

from fastapi import APIRouter, Depends, HTTPException
from app.schemas import AdminStatsOut
from app.dependencies import require_admin, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsOut)
async def get_stats(
    current_user: dict = Depends(require_admin),
    task_storage: TaskStorage = Depends(get_storage)
):
    """Получение статистики по всем задачам (только для admin)."""
    return task_storage.get_stats()


@router.delete("/tasks/{task_id}", status_code=204)
async def admin_delete_task(
    task_id: int,
    current_user: dict = Depends(require_admin),
    task_storage: TaskStorage = Depends(get_storage)
):
    """Удаление любой задачи администратором."""
    if not task_storage.delete(task_id):
        raise HTTPException(status_code=404, detail="Task not found")