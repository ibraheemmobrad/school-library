# Every developer and CI use these same commands. See CLAUDE.md.
SHELL := /bin/bash
.DEFAULT_GOAL := check
.PHONY: setup dev migrate test lint format deploy-check check

ENV_FILE := $(CURDIR)/.env

setup:
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example")
	cd backend && uv sync --frozen
	cd frontend && pnpm install --frozen-lockfile
	cd backend && uv run pre-commit install
	docker compose build

dev:
	@trap 'kill 0' EXIT; \
	(cd backend && uv run --env-file $(ENV_FILE) python manage.py runserver 8000) & \
	(cd frontend && pnpm dev) & \
	wait

migrate:
	cd backend && uv run --env-file $(ENV_FILE) python manage.py migrate
	cd backend && uv run --env-file $(ENV_FILE) python manage.py createcachetable

test:
	cd backend && uv run pytest
	cd frontend && pnpm test

lint:
	cd backend && uv run ruff check .
	cd frontend && pnpm lint && pnpm typecheck

format:
	cd backend && uv run ruff format .
	cd frontend && pnpm format

deploy-check:
	cd backend && uv run --env-file $(ENV_FILE) python manage.py check --deploy --fail-level WARNING --settings=config.settings.prod

check:
	cd backend && uv run ruff format --check .
	cd frontend && pnpm format:check
	cd frontend && pnpm check:api-types
	$(MAKE) lint
	$(MAKE) test
	cd backend && uv run python manage.py makemigrations --check --dry-run --settings=config.settings.test
