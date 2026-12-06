# Лабораторная работа №7 | Выполнил Тимонов Артём, 3МО -1

## Тема лабораторной работы

Транзакции и оптимизация запросов.

## Стек технологий

- ОС: Windows 10 22H2
- Python 3.12 (в Docker-контейнере)
- Docker (Client 24.0.2)
- Docker Compose 2.18.1
- FastAPI (>=0.115, <1.0), Uvicorn (>=0.32, <1.0)
- Pydantic 2.x, pydantic-settings (>=2.0, <3.0), email-validator (>=2.0, <3.0)
- PostgreSQL 16 (на скриншотах psql 16.16), SQLAlchemy (>=2.0, <3.0), psycopg2-binary (>=2.9, <3.0)
- Alembic (>=1.13, <2.0)
- PyJWT (>=2.8, <3.0), bcrypt (>=4.0, <5.0), python-multipart (>=0.0.9, <1.0)
- Pytest (>=8.0, <9.0), pytest-asyncio (>=0.23, <1.0), pytest-cov (>=4.0, <6.0), HTTPX (>=0.27, <1.0)
- Swagger UI

Диапазоны версий соответствуют `requirements.txt`.

## Запуск лабораторной работы

Запустить Docker Desktop. В корневой папке лабораторной выполнить:

```bash
docker compose up --build -d
```

- Swagger UI: http://localhost:8000/docs
- OpenAPI: http://localhost:8000/openapi.json
- API публикаций: http://localhost:8000/posts

Миграции Alembic выполняются автоматически при запуске API.

### Заполнение базы демонстрационными данными

```bash
docker compose exec api python -m scripts.seed_data
```

Скрипт создаёт демонстрационного пользователя и 2000 публикаций, если у него ещё нет публикаций. Команда выводит ID пользователя и количество записей.

### Анализ запросов и индексов

Подключиться к PostgreSQL:

```bash
docker compose exec db psql -U postgres -d app_db
```

Выполнить в psql (при необходимости заменить `1` на ID из вывода скрипта):

```sql
\d posts
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM posts WHERE user_id = 1;
SET enable_indexscan = off;
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM posts WHERE user_id = 1;
RESET enable_indexscan;
SET enable_seqscan = off;
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM posts WHERE user_id = 1;
RESET enable_seqscan;
```

Выйти из psql командой `\q`. При выборке большинства строк PostgreSQL может предпочесть Seq Scan; принудительный Index Scan используется для демонстрации работы индекса, а не для доказательства ускорения.

Для сравнения N+1 выполнить `GET /posts/naive` и `GET /posts` в Swagger UI (желательно иметь публикации нескольких авторов). SQL-запросы можно посмотреть в логах:

```bash
docker compose logs api
```

### Запуск тестов

```bash
docker compose exec api pytest
```

Тесты используют отдельную БД `app_db_test`, создаваемую автоматически при её отсутствии. После тестирования её таблицы удаляются.

Остановка приложения:

```bash
docker compose down
```

## Что реализовано

- Добавлена сущность Post (публикация) со связью с пользователем.
- Пакетное создание публикаций в одной транзакции; при нарушении ограничений целостности выполняется rollback, API возвращает 409 Conflict.
- Оптимистическая блокировка пользователей через поле `version` и `version_id_col` SQLAlchemy; обработка `StaleDataError` с возвратом 409 Conflict.
- Миграция Alembic `003`: таблица `posts`, индексы по `id`, `user_id`, `created_at`, уникальное ограничение `(user_id, title)` и поле `users.version`.
- Оптимизация N+1 с помощью `selectinload(Post.author)`; отдельный маршрут с ленивой загрузкой для сравнения количества SELECT-запросов.
- Анализ планов запросов PostgreSQL через `EXPLAIN (ANALYZE, BUFFERS)`, сравнение Seq Scan и Index Scan.
- Сохранены CRUD пользователей и JWT-аутентификация из предыдущей лабораторной.
- 38 автоматических тестов, включая 6 новых тестов для публикаций, атомарного отката, N+1 и конкурентного обновления. По представленному отчёту — 38 пройдено, 2 предупреждения.

| Метод | Маршрут | Описание |
| --- | --- | --- |
| POST | `/posts/bulk` | Пакетное создание публикаций |
| GET | `/posts` | Список публикаций с авторами (оптимизированный запрос) |
| GET | `/posts/naive` | Список публикаций с авторами (ленивая загрузка) |

## Скриншоты

### 1. Заполнение базы данных — 2000 публикаций

![Заполнение базы данных](lab7screensh/1.png)

### 2. Нарушение уникальности при пакетном создании — 409 Conflict

![Обработка нарушения целостности](lab7screensh/2.png)

### 3. Анализ плана запроса — Seq Scan

![Последовательное сканирование таблицы](lab7screensh/3.png)

### 4. Индексы таблицы posts и принудительный Index Scan

![Индексы и план индексного сканирования](lab7screensh/4.png)

### 5. Успешное прохождение всех 38 тестов

![Результаты pytest](lab7screensh/5.png)
