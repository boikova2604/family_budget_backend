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

### Запуск с Docker

```bash
# Запуск всех сервисов (PostgreSQL, Redis, приложение)
cd docker
docker-compose up -d
```

## Структура проекта

- `src/` - исходный код приложения
- `docker/` - Docker конфигурация
- `pyproject.toml` - конфигурация проекта и зависимости
- `.venv/` - виртуальное окружение (не добавляется в git)
