from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.posts import router as posts_router
from app.api.users import router as users_router
from app.handlers import register_handlers
from app.logging_config import setup_logging

setup_logging()

app = FastAPI(title="Лаба 7 — Транзакции и оптимизация", version="1.0")

register_handlers(app)
app.include_router(users_router)
app.include_router(auth_router)
app.include_router(posts_router)