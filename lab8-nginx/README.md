# Лабораторная работа №8 | Выполнил Тимонов Артём, 3МО -1

## Тема лабораторной работы

Nginx reverse proxy и безопасность.

## Стек технологий

- ОС: Windows 10 22H2
- Python 3.12 
- Docker (Client 24.0.2), Docker Compose 2.18.1
- Nginx 1.27, OpenSSL (генерация TLS-сертификата)
- FastAPI (>=0.115, <1.0), Uvicorn (>=0.32, <1.0)
- Pydantic 2.x, pydantic-settings (>=2.0, <3.0), email-validator (>=2.0, <3.0)
- PostgreSQL 16, SQLAlchemy (>=2.0, <3.0), psycopg2-binary (>=2.9, <3.0)
- Alembic (>=1.13, <2.0)
- PyJWT (>=2.8, <3.0), bcrypt (>=4.0, <5.0), python-multipart (>=0.0.9, <1.0)
- Pytest (>=8.0, <9.0), pytest-asyncio (>=0.23, <1.0), pytest-cov (>=4.0, <6.0), HTTPX (>=0.27, <1.0)
- HTML, CSS, JavaScript, Swagger UI

## Запуск лабораторной работы

Запустить Docker Desktop. В корневой папке лабораторной выполнить:

```bash
docker compose up --build -d
```

Миграции Alembic выполняются автоматически при запуске API. Nginx принимает запросы на портах 80 и 443, перенаправляет HTTP на HTTPS и проксирует запросы к FastAPI.

- Swagger UI: https://localhost/docs
- OpenAPI: https://localhost/openapi.json
- API пользователей: https://localhost/users
- Статическая страница: https://localhost/static/index.html

Для HTTPS используется самоподписанный сертификат, создаваемый при сборке образа Nginx. Браузер может предупреждать о недоверенном сертификате.

### Проверка Nginx, HTTPS и CORS

В PowerShell выполнить:

```powershell
curl.exe -i http://localhost/users
curl.exe -k -i https://localhost/users
curl.exe -k https://localhost/static/index.html
curl.exe -k -i -X OPTIONS https://localhost/users -H "Origin: http://localhost:3000" -H "Access-Control-Request-Method: GET"
```

Ожидается перенаправление HTTP (301), успешный HTTPS-запрос (200), выдача HTML и заголовок `Access-Control-Allow-Origin: http://localhost:3000` в ответе CORS. Параметр `-k` используется только для локальной проверки самоподписанного сертификата.

### Проверка авторизации

В Swagger UI зарегистрировать пользователя через `POST /auth/register`, затем войти через кнопку **Authorize** (в поле username указать email). Проверить `GET /auth/me`, доступ к `GET /admin/users` и изменение собственного профиля через `PUT /users/{user_id}`. Без токена административный маршрут возвращает 401, с токеном обычного пользователя — 403.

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

- Nginx как reverse proxy перед FastAPI; HTTP → HTTPS (301), TLS 1.2/1.3.
- Раздача статических HTML, CSS и JavaScript через `/static/` с кэшированием на 1 час; вывод списка пользователей на странице.
- Защитные HTTP-заголовки: HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy; ограничение размера тела запроса до 1 МБ и частоты запросов (10 запросов/с на IP, burst 20).
- Защита от SQL-инъекций с помощью параметризованных запросов SQLAlchemy ORM.
- JWT-аутентификация, хеширование паролей bcrypt, роли `user` и `admin`; миграция Alembic `004` добавляет поле `role`.
- Проверка прав владельца или администратора при изменении и удалении пользователей и удалении публикаций; отдельный административный маршрут.
- CORS через `CORSMiddleware` с разрешёнными источниками `https://localhost` и `http://localhost:3000` (настройка `CORS_ORIGINS`).
- 47 автоматических тестов, включая 7 новых тестов авторизации и 2 теста защиты от SQL-инъекций.

| Метод | Маршрут | Права доступа |
| --- | --- | --- |
| POST | `/auth/register`, `/auth/login` | Без токена |
| GET | `/auth/me` | Авторизованный пользователь |
| GET | `/admin/users` | Администратор |
| PUT, DELETE | `/users/{user_id}` | Владелец или администратор |
| DELETE | `/posts/{post_id}` | Владелец или администратор |

## Скриншоты

### 1. Перенаправление HTTP на HTTPS (301), успешный ответ API (200) и защитные заголовки

![HTTP и HTTPS через Nginx](lab8screensh/1.png)

### 2. Раздача статической HTML-страницы (продолжение вывода)

![Статические файлы через Nginx](lab8screensh/2.png)

### 3. Попытка SQL-инъекции при входе — 401 Unauthorized

![Проверка защиты от SQL-инъекций](lab8screensh/3.png)

### 4. Доступ к административному маршруту без токена — 401 Unauthorized

![Запрос без аутентификации](lab8screensh/4.png)

### 5. Регистрация пользователя и получение JWT-токена

![Регистрация и аутентификация](lab8screensh/5.png)

### 6. Доступ обычного пользователя к административному маршруту — 403 Forbidden

![Проверка роли администратора](lab8screensh/6.png)

### 7. Попытка изменить чужой профиль — 403 Forbidden

![Проверка прав владельца](lab8screensh/7.png)

### 8. Успешное изменение собственного профиля — 200 OK

![Изменение собственного профиля](lab8screensh/8.png)

### 9. Успешное прохождение всех 47 тестов

![Результаты pytest](lab8screensh/9.png)
