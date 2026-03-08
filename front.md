# Family Budget — спецификация API для бэкенда

Полное описание REST API, которое должен реализовать бэкенд. Фронтенд ожидает именно этот контракт.

---

## Базовый URL

```
/api
```

Пример: `https://api.example.com/api` или `http://localhost:8000/api`

---

## Общие требования

- **Content-Type:** `application/json` для запросов с телом
- **Cookies:** все защищённые эндпоинты используют HttpOnly cookies; клиент отправляет `credentials: 'include'`
- **Даты:** ISO 8601 или `YYYY-MM-DD`
- **UUID:** строка вида `550e8400-e29b-41d4-a716-446655440000`
- **Суммы:** строки, например `"150.50"`

---

## Аутентификация

### Cookies

| Cookie          | Path       | SameSite | Описание                    |
|-----------------|------------|----------|-----------------------------|
| `access_token`  | `/api`     | Lax      | JWT access (~15 мин)        |
| `refresh_token` | `/api/auth`| Strict   | Refresh (~30 дней)          |

### Рекомендуемый flow (SPA)

1. Логин: `POST /api/auth/login` → cookies
2. Проверка: `GET /api/auth/me`
3. Обновление при 401: `POST /api/auth/refresh`
4. Выход: `POST /api/auth/logout`

---

## Эндпоинты

### Auth

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/auth/sign-up` | Регистрация |
| POST | `/api/auth/login` | Вход (устанавливает cookies) |
| POST | `/api/auth/refresh` | Обновление токенов |
| POST | `/api/auth/logout` | Выход |
| GET  | `/api/auth/me` | Профиль текущего пользователя |

#### POST `/api/auth/sign-up`

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "name": "Иван",
  "second_name": "Иванов"
}
```

`name`, `second_name` — опционально.

**Response 201:**
```json
{
  "email": "user@example.com",
  "name": "Иван",
  "second_name": "Иванов",
  "access_token": "...",
  "refresh_token": "..."
}
```

---

#### POST `/api/auth/login`

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response 200:**
```json
{
  "ok": true
}
```

Cookies `access_token` и `refresh_token` устанавливаются в ответе.

---

#### POST `/api/auth/refresh`

Без тела. Cookies отправляются автоматически.

**Response 200:**
```json
{
  "ok": true
}
```

---

#### POST `/api/auth/logout`

**Response 204:** без тела.

---

#### GET `/api/auth/me`

Требует access cookie.

**Response 200:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "Иван",
  "second_name": "Иванов",
  "phone_number": null,
  "is_verify": false
}
```

---

### Категории

Все эндпоинты требуют аутентификации. Тип: `"income"` | `"expense"`.

| Метод  | Путь | Описание |
|--------|------|----------|
| GET    | `/api/category/` | Список категорий |
| GET    | `/api/category/{id}` | Одна категория |
| POST   | `/api/category/` | Создать |
| PUT    | `/api/category/{id}` | Обновить |
| DELETE | `/api/category/{id}` | Удалить |

#### GET `/api/category/`

**Query:** `category_type` — опционально: `"income"` | `"expense"`

**Response 200:**
```json
{
  "categories": [
    {
      "id": "uuid",
      "name": "Продукты",
      "description": "Еда",
      "category_type": "expense",
      "user_id": "uuid"
    }
  ],
  "total": 1
}
```

#### POST `/api/category/`

**Request:**
```json
{
  "name": "Продукты",
  "category_type": "expense",
  "description": "Еда и напитки"
}
```

**Response 201:** объект категории.

#### PUT `/api/category/{id}`

**Request:** частичный объект (только меняемые поля).

**Response 200:** объект категории.

#### DELETE `/api/category/{id}`

**Response 204:** без тела.

---

### Транзакции

Все эндпоинты требуют аутентификации.

| Метод  | Путь | Описание |
|--------|------|----------|
| GET    | `/api/transaction/` | Список с фильтрами |
| GET    | `/api/transaction/summary` | Сводка доходов/расходов |
| GET    | `/api/transaction/{id}` | Одна транзакция |
| POST   | `/api/transaction/` | Создать |
| PUT    | `/api/transaction/{id}` | Обновить |
| DELETE | `/api/transaction/{id}` | Удалить |

#### GET `/api/transaction/`

**Query:**
- `category_id` — UUID
- `start_date`, `end_date` — ISO 8601
- `min_amount`, `max_amount` — число
- `limit` — 1–1000, default 100
- `offset` — default 0

**Response 200:**
```json
{
  "transactions": [
    {
      "id": "uuid",
      "amount": "150.50",
      "description": "Продукты",
      "transaction_date": "2025-03-07T12:00:00Z",
      "category_id": "uuid",
      "user_id": "uuid"
    }
  ],
  "total": 42,
  "limit": 100,
  "offset": 0
}
```

#### GET `/api/transaction/summary`

**Query:** `start_date`, `end_date` — опционально, ISO 8601.

**Response 200:**
```json
{
  "total_income": "5000.00",
  "total_expense": "3200.50",
  "balance": "1799.50",
  "period_start": "2025-03-01T00:00:00Z",
  "period_end": "2025-03-31T23:59:59Z"
}
```

`period_start`, `period_end` — null, если даты не заданы.

#### POST `/api/transaction/`

**Request:**
```json
{
  "amount": "150.50",
  "category_id": "uuid",
  "description": "Продукты в магазине",
  "transaction_date": "2025-03-07T12:00:00Z"
}
```

`description`, `transaction_date` — опциональны.

**Response 201:** объект транзакции.

#### PUT `/api/transaction/{id}`

**Request:** частичный объект.

**Response 200:** объект транзакции.

#### DELETE `/api/transaction/{id}`

**Response 204:** без тела.

---

### Кредиты (Loans)

Все эндпоинты требуют аутентификации.

| Метод  | Путь | Описание |
|--------|------|----------|
| GET    | `/api/loan/` | Список кредитов |
| POST   | `/api/loan/` | Создать кредит |
| DELETE | `/api/loan/{id}` | Удалить кредит |

#### GET `/api/loan/`

**Response 200:**
```json
{
  "loans": [
    {
      "id": "uuid",
      "name": "Ипотека",
      "total_amount": "3000000.00",
      "remaining_amount": "2450000.00",
      "monthly_payment": "32500.00",
      "interest_rate": "12.5",
      "start_date": "2023-01-15",
      "end_date": null,
      "user_id": "uuid"
    }
  ],
  "total": 1
}
```

#### POST `/api/loan/`

**Request:**
```json
{
  "name": "Автокредит",
  "total_amount": "1500000",
  "remaining_amount": "1500000",
  "monthly_payment": "25000",
  "interest_rate": "15.0",
  "start_date": "2025-06-01",
  "end_date": "2030-06-01"
}
```

`end_date` — опционально. Суммы — строки.

**Response 201:** объект кредита.

#### DELETE `/api/loan/{id}`

**Response 204:** без тела.

---

### Вклады (Deposits)

Все эндпоинты требуют аутентификации.

| Метод  | Путь | Описание |
|--------|------|----------|
| GET    | `/api/deposit/` | Список вкладов |
| POST   | `/api/deposit/` | Создать вклад |
| DELETE | `/api/deposit/{id}` | Удалить вклад |

#### GET `/api/deposit/`

**Response 200:**
```json
{
  "deposits": [
    {
      "id": "uuid",
      "name": "Накопительный счёт",
      "amount": "125000.00",
      "interest_rate": "8.5",
      "start_date": "2024-01-01",
      "end_date": null,
      "user_id": "uuid"
    }
  ],
  "total": 1
}
```

#### POST `/api/deposit/`

**Request:**
```json
{
  "name": "Сберегательный",
  "amount": "500000",
  "interest_rate": "10.0",
  "start_date": "2025-03-01",
  "end_date": "2026-03-01"
}
```

`end_date` — опционально. Суммы — строки.

**Response 201:** объект вклада.

#### DELETE `/api/deposit/{id}`

**Response 204:** без тела.

---

### Health

| Метод | Путь | Описание |
|-------|------|----------|
| GET   | `/api/health` | Статус сервиса |
| GET   | `/api/health/db` | Статус БД |
| GET   | `/api/health/redis` | Статус Redis |

#### GET `/api/health`

**Response 200:**
```json
{
  "message": "Service is healthy"
}
```

---

## Коды ошибок

Формат:
```json
{
  "detail": "Текст ошибки",
  "error_type": "validation_error"
}
```

| Код | Описание |
|-----|----------|
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 429 | Too Many Requests |
| 500 | Internal Server Error |

---

## CORS

По умолчанию разрешён origin из `FRONTEND_ORIGIN`. Дополнительные origins — через `CORS_EXTRA_ORIGINS`.
