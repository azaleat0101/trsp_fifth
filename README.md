# Контрольная работа №5 - ТРСП
Выполнила студентка ЭФБО-02-24 Тухватуллина Азалия

Проект включает REST API для задач, WebSocket-чат, Docker-контейнеризацию и модульную архитектуру.

## Установка и запуск

### Локальный запуск

```bash
git clone <ссылка-на-репозиторий>
cd control_work_5

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

Приложение доступно на http://localhost:8000, документация на http://localhost:8000/docs

### Запуск в Docker
```bash
docker compose up --build
```

### Запуск тестов
```bash
pytest -v
```

## API Эндпоинты
### Задачи (tasks)

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/tasks` | Создать задачу |
| GET | `/tasks` | Список задач с фильтрацией |
| GET | `/tasks/{id}` | Получить задачу |
| PATCH | `/tasks/{id}/status` | Обновить статус |
| DELETE | `/tasks/{id}` | Удалить задачу |

### Пользователи (users)

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/users/me` | Текущий пользователь |
| GET | `/users/{id}` | Пользователь по ID |

### Администратор (admin)

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/admin/stats` | Статистика |
| DELETE | `/admin/tasks/{id}` | Удалить любую задачу |

### WebSocket

| Метод | URL | Описание |
|-------|-----|----------|
| WS | `/ws/rooms/{room_id}` | Подключение к комнате |
| GET | `/rooms/{room_id}/users` | Список пользователей |

### Системные

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/health` | Проверка состояния |

## Тестирование
```bash
# Все тесты
pytest -v

# Отдельные файлы
pytest tests/test_tasks.py -v
pytest tests/test_health.py -v
pytest tests/test_websocket.py -v
pytest tests/test_dependencies_and_routing.py -v
```

## Примеры запросов
```bash
# Создание задачи
curl -X POST http://localhost:8000/tasks \
  -H "X-User-Id: 10" \
  -H "Content-Type: application/json" \
  -d '{"title":"Тест","priority":1}'

# Получение задач
curl http://localhost:8000/tasks -H "X-User-Id: 10"

# Проверка здоровья
curl http://localhost:8000/health

# Администратор
curl http://localhost:8000/admin/stats \
  -H "X-User-Id: 1" \
  -H "X-User-Role: admin"
```

