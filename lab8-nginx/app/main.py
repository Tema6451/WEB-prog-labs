from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.posts import router as posts_router
from app.api.users import router as users_router
from app.config import settings
from app.handlers import register_handlers
from app.logging_config import setup_logging

setup_logging()

app = FastAPI(title="Лаба 8 — Nginx и безопасность", version="1.0")

register_handlers(app)
app.include_router(users_router)
app.include_router(auth_router)
app.include_router(posts_router)
app.include_router(admin_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)