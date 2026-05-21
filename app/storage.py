from typing import Dict, List, Optional
from threading import Lock


class TaskStorage:
    """Потокобезопасное хранилище задач в памяти."""

    def __init__(self):
        self._tasks: Dict[int, dict] = {}
        self._id_counter: int = 1
        self._lock = Lock()

    def create(self, task_data: dict) -> dict:
        """Создание новой задачи."""
        with self._lock:
            task_id = self._id_counter
            self._id_counter += 1
            task = {"id": task_id, **task_data}
            self._tasks[task_id] = task
            return task.copy()

    def get_by_id(self, task_id: int) -> Optional[dict]:
        """Получение задачи по ID."""
        task = self._tasks.get(task_id)
        return task.copy() if task else None

    def get_all(self, owner_id: int, status: Optional[str] = None,
                min_priority: Optional[int] = None) -> List[dict]:
        """Получение списка задач с фильтрацией."""
        result = []
        for task in self._tasks.values():
            if task["owner_id"] != owner_id:
                continue
            if status and task["status"] != status:
                continue
            if min_priority is not None and task["priority"] < min_priority:
                continue
            result.append(task.copy())
        return result

    def update_status(self, task_id: int, new_status: str) -> Optional[dict]:
        """Обновление статуса задачи."""
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task["status"] = new_status
                return task.copy()
        return None

    def delete(self, task_id: int) -> bool:
        """Удаление задачи."""
        with self._lock:
            if task_id in self._tasks:
                del self._tasks[task_id]
                return True
        return False

    def get_stats(self) -> dict:
        """Получение статистики по всем задачам."""
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self._tasks.values():
            status = task["status"]
            if status in by_status:
                by_status[status] += 1
        return {
            "total_tasks": len(self._tasks),
            "by_status": by_status
        }

    def clear(self):
        """Очистка хранилища (для тестов)."""
        with self._lock:
            self._tasks.clear()
            self._id_counter = 1


# Глобальный экземпляр хранилища
storage = TaskStorage()