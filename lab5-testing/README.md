# Лабораторная работа №5 | Выполнил Тимонов Артём, 3МО -1

## Тема лабораторной работы

Тестирование API.

## Стек технологий

- ОС: Windows 10 22H2
- Python 3.12.16 (в Docker-контейнере, по отчёту тестирования)
- Docker (Client 24.0.2)
- Docker Compose 2.18.1
- FastAPI (>=0.115, <1.0), Uvicorn (>=0.32, <1.0)
- Pydantic 2.x, pydantic-settings (>=2.0, <3.0), email-validator (>=2.0, <3.0)
- PostgreSQL 16, SQLAlchemy (>=2.0, <3.0), psycopg2-binary (>=2.9, <3.0)
- Alembic (>=1.13, <2.0)
- Pytest (>=8.0, <9.0), pytest-asyncio 0.26.0, pytest-cov 5.0.0
- HTTPX (>=0.27, <1.0), FastAPI TestClient, unittest.mock (MagicMock)
- Swagger UI

Диапазоны версий соответствуют `requirements.txt`; точные версии pytest-asyncio и pytest-cov указаны по скриншоту запуска тестов.

## Запуск лабораторной работы

Запустить Docker Desktop. В корневой папке лабораторной выполнить:

```bash
docker compose up --build -d
```

- API: http://localhost:8000/users
- Swagger UI: http://localhost:8000/docs

Миграции Alembic выполняются автоматически при запуске API.

### Запуск тестов

**Важно:** после тестирования фикстура удаляет таблицы выбранной базы данных. Чтобы сохранить данные приложения, создать отдельную пустую тестовую БД (один раз):

```bash
docker compose exec db createdb -U postgres lab5_test_db
```

Если БД с таким именем уже существует, использовать её только при условии, что она предназначена исключительно для тестов и не содержит важных данных.

Запуск всех тестов:

```bash
docker compose exec -e DB_NAME=lab5_test_db api pytest
```

Проверка покрытия кода:

```bash
docker compose exec -e DB_NAME=lab5_test_db api pytest --cov=app --cov-report=term-missing
```

Отдельный запуск модульных и интеграционных тестов:

```bash
docker compose exec -e DB_NAME=lab5_test_db api pytest tests/test_user_service.py
docker compose exec -e DB_NAME=lab5_test_db api pytest tests/test_users_api.py
```

Остановка приложения:

```bash
docker compose down
```

## Что реализовано

- 11 модульных тестов бизнес-логики `UserService` с использованием `MagicMock`.
- 13 интеграционных тестов REST API с использованием `TestClient` и PostgreSQL.
- Проверка CRUD-операций, уникальности email, валидации входных данных и HTTP-статусов 200, 201, 204, 404, 409 и 422.
- Проверка обычных и ошибочных сценариев, пустого списка пользователей и обновления без изменения email.
- Использование фикстур Pytest, подмена зависимости `get_db` и откат транзакций для изоляции тестов.
- Анализ покрытия кода с помощью pytest-cov.

### Результаты тестирования

По представленному отчёту:

| Показатель | Результат |
| --- | ---: |
| Модульные тесты | 11 |
| Интеграционные тесты | 13 |
| Успешно пройдено | 24 из 24 |
| Покрытие кода приложения | 97% |
| Предупреждения | 1 |

Покрытие `UserService`, репозитория и API-маршрутов — 100%.

## Скриншоты

### 1. Успешное прохождение всех 24 тестов

![Результаты запуска модульных и интеграционных тестов](lab5screensh/1.png)

### 2. Отчёт о покрытии кода тестами — 97%

![Отчёт pytest-cov о покрытии кода](lab5screensh/2.png)
