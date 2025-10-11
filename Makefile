# Family Budget Backend - Docker Compose Makefile
# Удобные команды для работы с Docker Compose

.PHONY: help build up down restart logs shell clean dev prod test lint format

# Переменные
DOCKER_COMPOSE = docker-compose -f docker/docker-compose.yml
DOCKER_COMPOSE_DEV = docker-compose -f docker/docker-compose.yml -f docker/docker-compose.dev.yml
DOCKER_COMPOSE_PROD = docker-compose -f docker/docker-compose.yml -f docker/docker-compose.prod.yml

# Цвета для вывода
GREEN = \033[0;32m
YELLOW = \033[1;33m
RED = \033[0;31m
NC = \033[0m # No Color

help: ## Показать справку по командам
	@echo "$(GREEN)Family Budget Backend - Docker Commands$(NC)"
	@echo ""
	@echo "$(YELLOW)Основные команды:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# =============================================================================
# Основные команды
# =============================================================================

build: ## Собрать все образы
	@echo "$(YELLOW)Сборка Docker образов...$(NC)"
	$(DOCKER_COMPOSE) build --no-cache

build-app: ## Собрать только образ приложения
	@echo "$(YELLOW)Сборка образа приложения...$(NC)"
	$(DOCKER_COMPOSE) build app

up: ## Запустить все сервисы
	@echo "$(YELLOW)Запуск всех сервисов...$(NC)"
	$(DOCKER_COMPOSE) up -d

up-build: ## Собрать и запустить все сервисы
	@echo "$(YELLOW)Сборка и запуск всех сервисов...$(NC)"
	$(DOCKER_COMPOSE) up -d --build

down: ## Остановить все сервисы
	@echo "$(YELLOW)Остановка всех сервисов...$(NC)"
	$(DOCKER_COMPOSE) down

restart: ## Перезапустить все сервисы
	@echo "$(YELLOW)Перезапуск всех сервисов...$(NC)"
	$(DOCKER_COMPOSE) restart

# =============================================================================
# Логи и мониторинг
# =============================================================================

logs: ## Показать логи всех сервисов
	$(DOCKER_COMPOSE) logs -f

logs-app: ## Показать логи приложения
	$(DOCKER_COMPOSE) logs -f app

logs-db: ## Показать логи базы данных
	$(DOCKER_COMPOSE) logs -f postgres

logs-redis: ## Показать логи Redis
	$(DOCKER_COMPOSE) logs -f redis

status: ## Показать статус сервисов
	$(DOCKER_COMPOSE) ps

# =============================================================================
# Разработка
# =============================================================================

dev: ## Запустить только БД и Redis для локальной разработки
	@echo "$(YELLOW)Запуск БД и Redis для локальной разработки...$(NC)"
	$(DOCKER_COMPOSE) up -d postgres redis
	@echo "$(GREEN)✅ База данных и Redis запущены$(NC)"
	@echo "$(YELLOW)Теперь запустите приложение локально:$(NC)"
	@echo "  make run-local"

dev-full: ## Запустить все сервисы включая приложение в dev режиме
	@echo "$(YELLOW)Запуск всех сервисов в режиме разработки...$(NC)"
	$(DOCKER_COMPOSE) up -d

run-local: ## Запустить приложение локально (требует запущенные БД и Redis)
	@echo "$(YELLOW)Запуск приложения локально...$(NC)"
	@echo "$(GREEN)Приложение доступно по адресу: http://localhost:8000$(NC)"
	@echo "$(GREEN)API документация: http://localhost:8000/api/docs$(NC)"
	uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

run-local-dev: dev run-local ## Полный запуск для локальной разработки (БД + Redis + приложение)

stop-local: ## Остановить только БД и Redis (для локальной разработки)
	@echo "$(YELLOW)Остановка БД и Redis...$(NC)"
	$(DOCKER_COMPOSE) stop postgres redis
	@echo "$(GREEN)✅ База данных и Redis остановлены$(NC)"

restart-local: stop-local dev ## Перезапустить БД и Redis для локальной разработки

shell: ## Подключиться к контейнеру приложения
	$(DOCKER_COMPOSE) exec app /bin/bash

shell-db: ## Подключиться к базе данных
	$(DOCKER_COMPOSE) exec postgres psql -U postgres -d postgres

# =============================================================================
# База данных
# =============================================================================

db-migrate: ## Выполнить миграции базы данных
	@echo "$(YELLOW)Выполнение миграций...$(NC)"
	$(DOCKER_COMPOSE) exec app alembic upgrade head

db-reset: ## Сбросить базу данных (удалить все данные)
	@echo "$(RED)ВНИМАНИЕ: Это удалит все данные!$(NC)"
	@read -p "Вы уверены? (y/N): " confirm && [ "$$confirm" = "y" ] || exit 1
	$(DOCKER_COMPOSE) down -v
	$(DOCKER_COMPOSE) up -d postgres redis
	@echo "$(GREEN)База данных сброшена$(NC)"

db-backup: ## Создать резервную копию базы данных
	@echo "$(YELLOW)Создание резервной копии...$(NC)"
	$(DOCKER_COMPOSE) exec postgres pg_dump -U postgres postgres > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)Резервная копия создана$(NC)"

# =============================================================================
# Тестирование и качество кода
# =============================================================================

test: ## Запустить тесты в Docker
	@echo "$(YELLOW)Запуск тестов в Docker...$(NC)"
	$(DOCKER_COMPOSE) exec app uv run pytest

test-local: ## Запустить тесты локально
	@echo "$(YELLOW)Запуск тестов локально...$(NC)"
	uv run pytest

test-cov: ## Запустить тесты с покрытием в Docker
	@echo "$(YELLOW)Запуск тестов с покрытием в Docker...$(NC)"
	$(DOCKER_COMPOSE) exec app uv run pytest --cov=src --cov-report=html

test-cov-local: ## Запустить тесты с покрытием локально
	@echo "$(YELLOW)Запуск тестов с покрытием локально...$(NC)"
	uv run pytest --cov=src --cov-report=html

lint: ## Запустить линтеры в Docker
	@echo "$(YELLOW)Запуск линтеров в Docker...$(NC)"
	$(DOCKER_COMPOSE) exec app uv run ruff check src/ tests/
	$(DOCKER_COMPOSE) exec app uv run mypy src/

lint-local: ## Запустить линтеры локально
	@echo "$(YELLOW)Запуск линтеров локально...$(NC)"
	uv run ruff check src/ tests/
	uv run mypy src/

format: ## Форматировать код в Docker
	@echo "$(YELLOW)Форматирование кода в Docker...$(NC)"
	$(DOCKER_COMPOSE) exec app uv run ruff format src/ tests/

format-local: ## Форматировать код локально
	@echo "$(YELLOW)Форматирование кода локально...$(NC)"
	uv run ruff format src/ tests/

format-check: ## Проверить форматирование кода в Docker
	@echo "$(YELLOW)Проверка форматирования в Docker...$(NC)"
	$(DOCKER_COMPOSE) exec app uv run ruff format --check src/ tests/

format-check-local: ## Проверить форматирование кода локально
	@echo "$(YELLOW)Проверка форматирования локально...$(NC)"
	uv run ruff format --check src/ tests/

# =============================================================================
# Очистка
# =============================================================================

clean: ## Остановить и удалить все контейнеры, сети, тома
	@echo "$(YELLOW)Очистка Docker ресурсов...$(NC)"
	$(DOCKER_COMPOSE) down -v --remove-orphans
	docker system prune -f

clean-images: ## Удалить неиспользуемые образы
	@echo "$(YELLOW)Удаление неиспользуемых образов...$(NC)"
	docker image prune -f

clean-all: clean clean-images ## Полная очистка (контейнеры, образы, тома)

# =============================================================================
# Утилиты
# =============================================================================

install: ## Установить зависимости локально
	@echo "$(YELLOW)Установка зависимостей...$(NC)"
	uv sync

check: format-check-local lint-local test-local ## Проверить код локально (форматирование, линтинг, тесты)

check-docker: format-check lint test ## Проверить код в Docker (форматирование, линтинг, тесты)

# =============================================================================
# Информация
# =============================================================================

info: ## Показать информацию о проекте
	@echo "$(GREEN)Family Budget Backend$(NC)"
	@echo "Версия: $(shell grep version pyproject.toml | cut -d'"' -f2)"
	@echo "Python: $(shell python --version 2>/dev/null || echo 'Не установлен')"
	@echo "Docker: $(shell docker --version 2>/dev/null || echo 'Не установлен')"
	@echo "Docker Compose: $(shell docker-compose --version 2>/dev/null || echo 'Не установлен')"
	@echo ""
	@echo "$(YELLOW)🚀 Быстрый старт для локальной разработки:$(NC)"
	@echo "  make run-local-dev    # Запустить всё (БД + Redis + приложение)"
	@echo "  make dev              # Только БД + Redis"
	@echo "  make run-local        # Только приложение"
	@echo ""
	@echo "$(YELLOW)📊 Тестирование и проверка:$(NC)"
	@echo "  make check            # Проверить код локально"
	@echo "  make test-local       # Тесты локально"
	@echo "  make lint-local       # Линтеры локально"
	@echo ""
	@echo "$(YELLOW)🌐 Доступные сервисы:$(NC)"
	@echo "  App: http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/api/docs"
	@echo "  PostgreSQL: localhost:5432"
	@echo "  Redis: localhost:6379"

# =============================================================================
# По умолчанию
# =============================================================================

.DEFAULT_GOAL := help
