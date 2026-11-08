from fastapi import FastAPI, Request
from pydantic import BaseModel

app = FastAPI(
    title="Лаба 1",
    description="Лабораторная работа по курсу 'Веб-программирование'",
    version="1.0",
)


# ---------- Схема для тела POST-запроса ----------
class EchoMessage(BaseModel):
    text: str


# ---------- Эндпоинты ----------
@app.get("/")
async def root():
    return {
        "message": "Это мой первый сервер!",
        "framework": "FastAPI",
        "hint": "Документация доступна по адресу /docs",
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/greet")
async def greet(name: str = "мир"):
    return {"message": f"Привет, {name}!"}


@app.get("/request-info")
async def request_info(request: Request):
    return {
        "method": request.method,
        "path": request.url.path,
        "query_params": dict(request.query_params),
        "headers": dict(request.headers),
        "client": {
            "host": request.client.host if request.client else None,
            "port": request.client.port if request.client else None,
        },
    }


@app.post("/echo")
async def echo(payload: EchoMessage):
    return {"you_sent": payload.text, "length": len(payload.text)}