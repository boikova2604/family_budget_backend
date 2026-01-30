# family_budget_backend
Дипломная работа 

## Установка и настройка

### Создание виртуального окружения

Проект использует Python 3.13 и `uv` для управления зависимостями.

#### Вариант 1: Использование uv (рекомендуется)

```bash
# Установка uv (если не установлен)
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env

# Создание виртуального окружения
uv venv

# Установка зависимостей
uv sync

# Активация виртуального окружения
source .venv/bin/activate
```

#### Вариант 2: Использование стандартного venv

```bash
# Создание виртуального окружения
python3 -m venv venv

# Активация виртуального окружения
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

#### Быстрая активация

Используйте готовый скрипт:
```bash
./activate.sh
```

### Запуск приложения

```bash
# Активируйте виртуальное окружение
source .venv/bin/activate

# Запустите приложение
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Запуск тестов

Через Makefile (нужен [uv](https://docs.astral.sh/uv/) и Python 3.13):

```bash
make help          # список всех команд

make install       # установить зависимости (в т.ч. dev)
make test          # запустить тесты
make test-cov      # тесты с отчётом покрытия
make test-fast     # тесты без покрытия (быстрее)
make test-docker   # тесты в Docker (собирается образ с dev-зависимостями)
```

Или напрямую:

```bash
uv sync --dev
uv run pytest tests/ -v
```

### Запуск с Docker

Проект включает удобный Makefile для управления Docker Compose:

```bash
# Показать все доступные команды
make help

# Запустить все сервисы
make up

# Собрать и запустить
make up-build

# Остановить все сервисы
make down

# Запуск в режиме разработки (только БД и Redis)
make dev

# Показать логи
make logs

# Подключиться к контейнеру приложения
make shell
```

**Доступные сервисы:**
- App (FastAPI): http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### Traefik (JWT, Google OAuth, реальный IP, рейт-лимит)

В `docker/docker-compose.yml` добавлен **Traefik v3** как обратный прокси перед API:

- **Плагин JWT** — проверка Bearer JWT на уровне прокси (опционально).
- **Плагин Google OIDC** — аутентификация через Google OAuth (опционально).
- **Реальный IP клиента** — `X-Forwarded-For` / `X-Real-IP`, бэкенд использует `utils.client_ip.get_client_ip(request)`.
- **Рейт-лимит по реальному IP** — встроенный middleware Traefik + Redis-лимиты в приложении по IP.

После `make up` API доступен через Traefik: `http://localhost/api/...` (порт 80) и напрямую: `http://localhost:8001/api/...`.

Подробно: [docker/TRAEFIK.md](docker/TRAEFIK.md).

Подробная документация по Docker командам: [DOCKER.md](DOCKER.md)

### Отправка писем (Email)

Сервис отправки email через SMTP используется для верификации email при регистрации и для сброса пароля. По умолчанию отключён (`EMAIL_ENABLED=false`). Для включения задайте переменные окружения (SMTP-хост, порт, логин/пароль, отправитель) и `EMAIL_ENABLED=true`. Подробно: [EMAIL.md](EMAIL.md).

## Структура проекта

- `src/` - исходный код приложения
- `docker/` - Docker конфигурация
- `pyproject.toml` - конфигурация проекта и зависимости
- `.venv/` - виртуальное окружение (не добавляется в git)

## Auth cookies and endpoints (SPA-ready)

- Базовый префикс API: `/api`
- Cookies HttpOnly:
  - `access_token`: Path=`/api`, SameSite=Lax, Secure
  - `refresh_token`: Path=`/api/auth`, SameSite=Strict, Secure
- Контракты:
  - `POST /api/auth/login` — принимает `{ email, password }`, устанавливает cookies, возвращает `{ ok: true }`
  - `POST /api/auth/refresh` — читает refresh cookie, ротирует, возвращает `{ ok: true }`
  - `POST /api/auth/logout` — отзывает refresh и чистит cookies, `204`
  - `GET /api/auth/me` — возвращает профиль пользователя по access cookie

### Настройка окружения

Переменные окружения (по умолчанию подходят для локальной разработки):

```
JWT_SECRET=dev-secret
JWT_ALG=HS256
ACCESS_TTL_SECONDS=900
FRONTEND_ORIGIN=http://localhost:5173
COOKIE_SECURE=false  # true для HTTPS
```

### Тестирование локально (curl)

```bash
# Login (создаёт cookies)
curl -i -X POST http://localhost:8000/api/auth/login \
  -H 'Content-Type: application/json' \
  --data '{"email":"user@example.com","password":"pass"}' \
  -c cookies.txt -b cookies.txt

# Me (использует access cookie)
curl -i http://localhost:8000/api/auth/me -b cookies.txt -c cookies.txt

# Refresh (ротирует refresh, выдаёт новые cookies)
curl -i -X POST http://localhost:8000/api/auth/refresh -b cookies.txt -c cookies.txt

# Logout (удаляет cookies)
curl -i -X POST http://localhost:8000/api/auth/logout -b cookies.txt -c cookies.txt
```
