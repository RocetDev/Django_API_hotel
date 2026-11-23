# Hotel Backend — REST API (DRF + JWT + Swagger)

RESTful API отеля: номера, пользователи, бронирование.

## Стек
- Python 3.12, Django, Django REST Framework
- PostgreSQL 17 (docker)
- JWT: djangorestframework-simplejwt
- Swagger: drf-spectacular

## Запуск

```bash
# 1. Поднять PostgreSQL
docker run -d --name postgres-db -p 5433:5432 \
  -e POSTGRES_DB=altheledb -e POSTGRES_USER=user -e POSTGRES_PASSWORD=12345 \
  postgres:17-alpine

# 2. Переменные окружения (локальный запуск)
export POSTGRES_HOST=localhost POSTGRES_PORT=5433 \
       POSTGRES_DB=altheledb POSTGRES_USER=user POSTGRES_PASSWORD=12345

# 3. Миграции и суперюзер
uv run python manage.py migrate
uv run python manage.py createsuperuser

# 4. Сервер
uv run python manage.py runserver
```

## Тесты

```bash
uv run python manage.py test hotel_api --settings=hotel_backend.settings_test
```

## Эндпоинты

| Метод | URL | Описание |
|---|---|---|
| POST | `/api/auth/register/` | регистрация (без токена) |
| POST | `/api/auth/token/` | получение JWT (username, password) |
| POST | `/api/auth/token/refresh/` | обновление access-токена |
| GET/PATCH | `/api/auth/me/` | свои данные (посмотреть/заполнить) |
| CRUD | `/api/users/`, `/api/users/{id}/` | пользователи (юзер видит только себя) |
| CRUD | `/api/rooms/`, `/api/rooms/{id}/` | номера |
| CRUD | `/api/bookings/`, `/api/bookings/{id}/` | брони (юзер — свои, админ — все) |
| GET | `/api/schema/` | OpenAPI-схема |
| GET | `/api/docs/` | **Swagger UI (кнопка Authorize)** |

## Быстрый пример

```bash
# регистрация
curl -X POST localhost:8000/api/auth/register/ -H "Content-Type: application/json" \
  -d '{"username":"ivan","password":"Str0ngPass!123","first_name":"Иван","last_name":"Иванов","age":25}'

# JWT
curl -X POST localhost:8000/api/auth/token/ -H "Content-Type: application/json" \
  -d '{"username":"ivan","password":"Str0ngPass!123"}'

# запрос с токеном
curl localhost:8000/api/rooms/ -H "Authorization: Bearer <ACCESS>"
```

## Особенности
- **3 связанные таблицы**: `hotel_api.User` ← `Booking` → `Room`
- **JWT обязателен** на всех эндпоинтах, кроме регистрации и получения токена
- **Пагинация** всех list-endpoints (PageNumberPagination, 10 на страницу, `?page=2`)
- **Swagger** с кнопкой **Authorize**: вставить `access` токен → авторизованные запросы из браузера
- Бронь при `DELETE` не удаляется, а получает статус `cancelled` (отмена бронирования)
- `final_price` считается автоматически: цена номера × кол-во ночей, с проверкой пересечения дат
- Модели наследуют `created_time`/`updated_time` от абстрактного `TimeStampedModel`
