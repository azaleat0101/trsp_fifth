import os
from fastapi import FastAPI
from app.routers import tasks, users, admin, websocket
from app.schemas import HealthOut

app = FastAPI(
    title="Control Work 5 API",
    description="API для управления задачами с WebSocket-чатом",
    version="1.0.0"
)

# Подключаем роутеры
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket.router)


@app.get("/health", response_model=HealthOut)
async def health_check():
    """Проверка состояния приложения."""
    env = os.getenv("APP_ENV", "local")
    return {"status": "ok", "env": env}