# Family Budget Backend - Docker Compose Management

.PHONY: help build up down restart logs shell test test-cov test-fast test-docker install clean dev prod

# Default target
help:
	@echo "Available commands:"
	@echo ""
	@echo "Tests (local):"
	@echo "  test        - Run tests locally (uv run pytest)"
	@echo "  test-cov    - Run tests with coverage report"
	@echo "  test-fast   - Run tests without coverage (faster)"
	@echo "  test-docker - Run tests in Docker (builds test image)"
	@echo ""
	@echo "Setup:"
	@echo "  install     - Install dependencies (uv sync --dev)"
	@echo ""
	@echo "Docker:"
	@echo "  build      - Build Docker images"
	@echo "  up         - Start all services"
	@echo "  down       - Stop all services"
	@echo "  restart    - Restart all services"
	@echo "  logs       - Show logs for all services"
	@echo "  logs-app   - Show logs for app service only"
	@echo "  shell      - Open shell in app container"
	@echo "  clean      - Remove containers and volumes"
	@echo "  dev        - Start development environment"
	@echo "  prod       - Start production environment"

# Build images
build:
	docker compose -f docker/docker-compose.yml build

# Start services
up:
	docker compose -f docker/docker-compose.yml up -d

# Stop services
down:
	docker compose -f docker/docker-compose.yml down

# Restart services
restart: down up

# Show logs
logs:
	docker compose -f docker/docker-compose.yml logs -f

# Show app logs only
logs-app:
	docker compose -f docker/docker-compose.yml logs -f fastapi_app

# Open shell in app container
shell:
	docker compose -f docker/docker-compose.yml exec fastapi_app /bin/bash

# --- Tests (local, no Docker) ---
# Install dev dependencies
install:
	uv sync --dev

# Run tests locally (preferred: use uv)
test:
	uv run pytest tests/ -v

# Run tests with coverage
test-cov:
	uv run pytest tests/ -v --cov=src --cov-report=term-missing --cov-report=html:htmlcov

# Run tests without coverage (faster)
test-fast:
	uv run pytest tests/ -v --no-cov

# Run tests in Docker (builds image with dev deps and tests)
test-docker:
	docker build -f docker/Dockerfile --target test -t family-budget-test .
	docker run --rm family-budget-test uv run pytest tests/ -v --no-cov

# Clean up containers and volumes
clean:
	docker compose -f docker/docker-compose.yml down -v --remove-orphans
	docker system prune -f

# Development environment
dev:
	docker compose -f docker/docker-compose.yml up -d --build

# Production environment
prod:
	docker compose -f docker/docker-compose.prod.yml up -d --build

# Database operations
db-migrate:
	docker compose -f docker/docker-compose.yml exec fastapi_app alembic upgrade head

db-downgrade:
	docker compose -f docker/docker-compose.yml exec fastapi_app alembic downgrade -1

db-reset:
	docker compose -f docker/docker-compose.yml exec fastapi_app alembic downgrade base
	docker compose -f docker/docker-compose.yml exec fastapi_app alembic upgrade head

# Migration management
migrate-create:
	@read -p "Enter migration message: " message; \
	docker compose -f docker/docker-compose.yml exec fastapi_app python src/scripts/migrate.py create "$$message"

migrate-current:
	docker compose -f docker/docker-compose.yml exec fastapi_app python src/scripts/migrate.py current

migrate-history:
	docker compose -f docker/docker-compose.yml exec fastapi_app python src/scripts/migrate.py history

migrate-check:
	docker compose -f docker/docker-compose.yml exec fastapi_app python src/scripts/migrate.py check

# Deploy migrations to remote server
deploy-migrations:
	docker compose -f docker/docker-compose.yml exec fastapi_app python src/scripts/deploy_migrations.py

# Health check
health:
	@echo "Checking service health..."
	@docker compose -f docker/docker-compose.yml ps
	@echo "\nTesting API endpoint..."
	@curl -f http://localhost:8000/api/health || echo "API not responding"
