import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.errors import BusinessError

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

logger = logging.getLogger("lab6")


def error_response(status_code: int, error_type: str, message: str, details: list | None = None) -> JSONResponse:
    body = {"error": {"type": error_type, "message": message}}
    if details is not None:
        body["error"]["details"] = details
    return JSONResponse(status_code=status_code, content=body)


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(BusinessError)
    async def business_error_handler(request: Request, exc: BusinessError):
        logger.warning("Бизнес-ошибка %s %s: %s", request.method, request.url.path, exc.message)
        return error_response(exc.status_code, exc.error_type, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError):
        details = [
            {"field": ".".join(str(part) for part in err["loc"][1:]), "type": err["type"], "message": err["msg"]}
            for err in exc.errors()
        ]
        logger.warning("Ошибка валидации %s %s: %s", request.method, request.url.path, details)
        return error_response(status.HTTP_422_UNPROCESSABLE_CONTENT, "validation_error", "Некорректные входные данные", details)

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(request: Request, exc: StarletteHTTPException):
        logger.warning("HTTP-ошибка %s %s: %s %s", request.method, request.url.path, exc.status_code, exc.detail)
        return error_response(exc.status_code, "http_error", str(exc.detail))

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception):
        logger.exception("Необработанная ошибка %s %s", request.method, request.url.path)
        return error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, "internal_error", "Внутренняя ошибка сервера")

    @app.exception_handler(StaleDataError)
    async def stale_data_handler(request: Request, exc: StaleDataError):
        logger.warning("Конфликт версий %s %s", request.method, request.url.path)
        return error_response(409, "conflict", "Данные изменены другим запросом, повторите попытку")

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        logger.warning("Нарушение целостности %s %s", request.method, request.url.path)
        return error_response(409, "conflict", "Нарушение ограничения целостности данных")