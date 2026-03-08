# Family Budget API — документация для фронтенда

## Базовый URL

```
/api
```

Пример: `https://api.example.com/api` или `http://localhost:8000/api`

---

## Аутентификация

API поддерживает **два способа** передачи токена:

1. **HttpOnly cookies** (рекомендуется для SPA) — токены устанавливаются при логине, все запросы с `credentials: 'include'`.
2. **Authorization: Bearer** — альтернатива, если cookie не подходят (например, мобильное приложение).

⚠️ **Важно**: все запросы (login, /me, и т.д.) должны идти на **один и тот же** base URL (одинаковый хост и порт). Иначе возможна ошибка «Signature verification failed» из‑за разных cookie/токенов.

### Cookies

| Cookie           | Path       | SameSite | Описание                          |
|------------------|------------|----------|-----------------------------------|
| `access_token`   | `/api`     | Lax      | JWT access-токен (~15 мин)        |
| `refresh_token`  | `/api/auth`| Strict   | Refresh-токен (~30 дней)          |

### Рекомендуемый flow (SPA)

1. **Логин**: `POST /api/auth/login` — отправляешь `{ email, password }`, получаешь `{ ok: true }` и cookies
2. **Проверка сессии**: `GET /api/auth/me` — если есть access cookie, вернётся профиль
3. **Обновление токена**: при 401 на защищённом эндпоинте — `POST /api/auth/refresh` (cookies отправятся автоматически), затем повторить запрос
4. **Выход**: `POST /api/auth/logout` — cookies очищаются

### Настройка fetch/axios

```javascript
// fetch
fetch('https://api.example.com/api/auth/me', {
  credentials: 'include'
});

// axios
axios.defaults.withCredentials = true;
```

---

## CORS

По умолчанию разрешён origin из `FRONTEND_ORIGIN` (часто `http://localhost:5173` или `http://localhost:8080`).  
Дополнительные origins через `CORS_EXTRA_ORIGINS` (через запятую).

---

## Эндпоинты

### Auth

#### POST `/api/auth/sign-up`

Регистрация. Возвращает токены в JSON (cookies не устанавливаются).

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "name": "Иван",
  "second_name": "Иванов"
}
```

- `email` — обязательный, валидный email
- `password` — обязательный
- `name`, `second_name` — необязательные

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

#### POST `/api/auth/login` ⭐ (SPA)

Логин с установкой cookies. Рекомендуется для SPA.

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

#### POST `/api/auth/refresh` ⭐ (SPA)

Обновление токенов по refresh cookie. Должен вызываться при 401.

**Request:** без тела. Cookies отправляются автоматически.

**Response 200:**
```json
{
  "ok": true
}
```

Новые cookies устанавливаются в ответе.

---

#### POST `/api/auth/logout`

Выход. Отзывает токены на сервере и удаляет cookies.

**Response 204:** без тела.

---

#### GET `/api/auth/me`

Профиль текущего пользователя. Требует access cookie.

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

#### POST `/api/auth/sign-in` (legacy)

Логин с возвратом токенов в JSON + установка cookies. Альтернатива `/login` для обратной совместимости.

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
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer"
}
```

---

#### POST `/api/auth/refresh-token` (legacy)

Обновление по refresh токену из тела запроса.

**Request:**
```json
{
  "refresh_token": "..."
}
```

**Response 200:**
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer"
}
```

---

#### POST `/api/auth/verify-email`

Подтверждение email по токену из письма.

**Request:**
```json
{
  "token": "verify_token_from_email"
}
```

**Response 200:**
```json
{
  "message": "Successfully verify."
}
```

---

### Категории

Все эндпоинты требуют аутентификации (access cookie).

Тип категории: `"income"` | `"expense"`.

#### POST `/api/category/`

Создать категорию.

**Request:**
```json
{
  "name": "Продукты",
  "category_type": "expense",
  "description": "Еда и напитки"
}
```

- `name` — обязательный, 1–100 символов
- `category_type` — обязательный, `"income"` или `"expense"`
- `description` — необязательный, до 255 символов

**Response 201:**
```json
{
  "id": "uuid",
  "name": "Продукты",
  "description": "Еда и напитки",
  "category_type": "expense",
  "user_id": "uuid"
}
```

---

#### GET `/api/category/`

Список категорий пользователя.

**Query:**
- `category_type` — необязательно, фильтр: `"income"` или `"expense"`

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

---

#### GET `/api/category/{category_id}`

Получить одну категорию.

**Response 200:**
```json
{
  "id": "uuid",
  "name": "Продукты",
  "description": null,
  "category_type": "expense",
  "user_id": "uuid"
}
```

---

#### PUT `/api/category/{category_id}`

Обновить категорию.

**Request:** все поля необязательные, указывать только то, что меняется.
```json
{
  "name": "Продукты питания",
  "description": "Обновлённое описание",
  "category_type": "expense"
}
```

**Response 200:** объект категории (как в GET).

---

#### DELETE `/api/category/{category_id}`

Удалить категорию.

**Response 204:** без тела.

---

### Транзакции

Все эндпоинты требуют аутентификации (access cookie).

#### POST `/api/transaction/`

Создать транзакцию.

**Request:**
```json
{
  "amount": "150.50",
  "category_id": "Продукты",
  "description": "Продукты в магазине",
  "transaction_date": "2025-03-07T12:00:00Z"
}
```

- `amount` — обязательный, строго положительное число (строка или число)
- `category_id` — обязательный, **UUID** или **название категории** (строка, например `"Зарплата"`)
- `description` — необязательный
- `transaction_date` — необязательный, ISO 8601; по умолчанию — текущее время

**Response 201:**
```json
{
  "id": "uuid",
  "amount": "150.50",
  "description": "Продукты в магазине",
  "transaction_date": "2025-03-07T12:00:00Z",
  "category_id": "uuid",
  "user_id": "uuid"
}
```

---

#### GET `/api/transaction/`

Список транзакций с фильтрами и пагинацией.

**Query:**
- `category_id` — UUID, фильтр по категории
- `start_date` — ISO 8601, начало периода
- `end_date` — ISO 8601, конец периода
- `min_amount` — число ≥ 0
- `max_amount` — число ≥ 0
- `limit` — 1–1000, по умолчанию 100
- `offset` — по умолчанию 0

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

---

#### GET `/api/transaction/summary`

Сводка по доходам и расходам.

**Query:**
- `start_date` — ISO 8601 (необязательно)
- `end_date` — ISO 8601 (необязательно)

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

`period_start` и `period_end` — null, если даты не заданы.

---

#### GET `/api/transaction/{transaction_id}`

Получить одну транзакцию.

**Response 200:** объект транзакции (как в списке).

---

#### PUT `/api/transaction/{transaction_id}`

Обновить транзакцию.

**Request:** все поля необязательные.
```json
{
  "amount": "200.00",
  "category_id": "Продукты",
  "description": "Обновлённое описание",
  "transaction_date": "2025-03-08T10:00:00Z"
}
```

- `category_id` — UUID или название категории (строка)

**Response 200:** объект транзакции.

---

#### DELETE `/api/transaction/{transaction_id}`

Удалить транзакцию.

**Response 204:** без тела.

---

### Кредиты (Loans)

Все эндпоинты требуют аутентификации (access cookie).

#### GET `/api/loan/`

Список кредитов пользователя.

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
      "interest_rate": "12.50",
      "start_date": "2023-01-15",
      "end_date": null,
      "user_id": "uuid"
    }
  ],
  "total": 1
}
```

---

#### POST `/api/loan/`

Создать кредит.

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

- `name` — обязательный, 1–200 символов
- `total_amount` — обязательный, строка или число > 0
- `remaining_amount` — обязательный, строка или число ≥ 0
- `monthly_payment` — обязательный, строка или число > 0
- `interest_rate` — обязательный, строка или число ≥ 0
- `start_date` — обязательный, `YYYY-MM-DD`
- `end_date` — необязательный, `YYYY-MM-DD`

**Response 201:** объект кредита (как в списке).

---

#### DELETE `/api/loan/{loan_id}`

Удалить кредит.

**Response 204:** без тела.

---

### Вклады (Deposits)

Все эндпоинты требуют аутентификации (access cookie).

#### GET `/api/deposit/`

Список вкладов пользователя.

**Response 200:**
```json
{
  "deposits": [
    {
      "id": "uuid",
      "name": "Накопительный счёт",
      "amount": "125000.00",
      "interest_rate": "8.50",
      "start_date": "2024-01-01",
      "end_date": null,
      "user_id": "uuid"
    }
  ],
  "total": 1
}
```

---

#### POST `/api/deposit/`

Создать вклад.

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

- `name` — обязательный, 1–200 символов
- `amount` — обязательный, строка или число > 0
- `interest_rate` — обязательный, строка или число ≥ 0
- `start_date` — обязательный, `YYYY-MM-DD`
- `end_date` — необязательный, `YYYY-MM-DD`

**Response 201:** объект вклада (как в списке).

---

#### DELETE `/api/deposit/{deposit_id}`

Удалить вклад.

**Response 204:** без тела.

---

### Health

#### GET `/api/health`

Проверка работоспособности сервиса.

**Response 200:**
```json
{
  "message": "Service is healthy"
}
```

---

#### GET `/api/health/db`

Проверка подключения к БД.

**Response 200:**
```json
{
  "message": "Database connection is healthy"
}
```

---

#### GET `/api/health/redis`

Проверка подключения к Redis.

**Response 200:**
```json
{
  "message": "Redis connection is healthy"
}
```

---

## Коды ошибок

Все ошибки возвращаются в формате:

```json
{
  "detail": "Текст ошибки",
  "error_type": "validation_error"
}
```

| Код | Описание |
|-----|----------|
| 400 | Bad Request — неверные данные |
| 401 | Unauthorized — не авторизован или токен истёк |
| 403 | Forbidden — нет прав |
| 404 | Not Found — ресурс не найден |
| 429 | Too Many Requests — превышен rate limit |
| 500 | Internal Server Error |

---

## Rate limit

- **Login** — до 10 попыток в минуту на один email
- **Refresh** — до 20 запросов в минуту на IP

При превышении — 429.

---

## Форматы данных

- **Даты**: ISO 8601, например `2025-03-07T12:00:00Z`
- **UUID**: строка вида `550e8400-e29b-41d4-a716-446655440000`
- **Decimal (суммы)**: строка или число, например `"150.50"` или `150.50`
