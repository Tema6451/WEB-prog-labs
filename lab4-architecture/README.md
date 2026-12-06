# Лабораторная работа №4 | Выполнил Тимонов Артём, 3МО -1

## Тема лабораторной работы

Архитектура приложения с разделением слоёв.

## Стек технологий

- ОС: Windows 10 22H2
- Python 3.12 (Docker-образ `python:3.12-slim`)
- Docker Client 24.0.2
- Docker Compose 2.18.1
- FastAPI (>=0.115, <1.0)
- Uvicorn (>=0.32, <1.0)
- Pydantic 2.x, pydantic-settings (>=2.0, <3.0)
- Email-validator (>=2.0, <3.0)
- PostgreSQL 16 (`postgres:16-alpine`)
- SQLAlchemy (>=2.0, <3.0)
- Psycopg2-binary (>=2.9, <3.0)
- Alembic (>=1.13, <2.0)
- OpenAPI 3.1 / Swagger UI

## Запуск лабораторной работы

Запустить Docker Desktop. В корневой папке лабораторной выполнить:

```bash
docker compose up --build -d
```

Миграции Alembic применяются автоматически при запуске API после готовности базы данных. Дополнительная настройка `.env` для запуска через Docker Compose не требуется.

- API: http://localhost:8000/users
- Swagger UI: http://localhost:8000/docs
- OpenAPI: http://localhost:8000/openapi.json

Подключение к PostgreSQL:

```bash
docker compose exec db psql -U postgres -d app_db
```

Остановка приложения:

```bash
docker compose down
```

## Что реализовано

- Разделение приложения на слои Handler / Service / Repository.
- Внедрение зависимостей (Dependency Injection) через `Depends` в FastAPI.
- Конфигурация подключения к базе данных через переменные окружения с помощью pydantic-settings.
- CRUD-операции с пользователями в PostgreSQL через SQLAlchemy ORM.
- Миграция таблицы `users` с помощью Alembic, включая уникальный индекс по email.
- Сохранение данных в Docker volume `postgres_data`.
- Валидация входных данных, проверка уникальности email, обработка и логирование ошибок.

### Архитектура приложения

| Слой | Файл | Назначение |
|---|---|---|
| Handler | `app/api/users.py` | Обработка HTTP-запросов |
| Service | `app/services/user_service.py` | Бизнес-логика |
| Repository | `app/repositories/user_repository.py` | Работа с базой данных |

### API-маршруты

| Метод | Маршрут | Описание |
|---|---|---|
| POST | `/users` | Создание пользователя |
| GET | `/users` | Получение списка пользователей |
| GET | `/users/{user_id}` | Получение пользователя по ID |
| PUT | `/users/{user_id}` | Обновление пользователя |
| DELETE | `/users/{user_id}` | Удаление пользователя |

## Скриншоты

### 1. Документация API в Swagger UI

![Скриншот 1](lab4screensh/1.png)

### 2. Создание пользователя (201 Created)

![Скриншот 2](lab4screensh/2.png)

### 3. Получение списка пользователей (200 OK)

![Скриншот 3](lab4screensh/3.png)

### 4. Проверка сохранения данных после перезапуска API

![Скриншот 4](lab4screensh/4.png)

### 5. Список таблиц PostgreSQL (`users` и `alembic_version`)

![Скриншот 5](lab4screensh/5.png)

### 6. Структура таблицы `users` и её индексы

![Скриншот 6](lab4screensh/6.png)

### 7. Проверка сохранённых данных с помощью `SELECT * FROM users;`

![Скриншот 7](lab4screensh/7.png)
