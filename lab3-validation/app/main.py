from fastapi import FastAPI, HTTPException, Response, status

from app import storage
from app.errors import EmailAlreadyExistsError
from app.handlers import register_handlers
from app.logging_config import setup_logging
from app.schemas import User, UserCreate, UserUpdate

setup_logging()

app = FastAPI(
    title="Лаба 3 — Валидация и обработка ошибок",
    version="1.0",
)

register_handlers(app)


@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate):
    if storage.find_by_email(payload.email) is not None:
        raise EmailAlreadyExistsError()
    return storage.create_user(payload.model_dump())


@app.get("/users", response_model=list[User])
async def get_users():
    return storage.list_users()


@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    user = storage.get_user(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@app.put("/users/{user_id}", response_model=User)
async def update_user(user_id: int, payload: UserUpdate):
    existing = storage.get_user(user_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    found = storage.find_by_email(payload.email)
    if found is not None and found["id"] != user_id:
        raise EmailAlreadyExistsError()
    user = storage.update_user(user_id, payload.model_dump())
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    if not storage.delete_user(user_id):
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return Response(status_code=status.HTTP_204_NO_CONTENT)