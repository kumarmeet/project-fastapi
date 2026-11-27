.PHONY: migrate-init migrate-create migrate-up migrate-down dev start venv

migrate-init:
	uv run alembic init -t async migrations

migrate-create:
	uv run alembic revision --autogenerate -m "$(msg)"

migrate-up:
	uv run alembic upgrade head

migrate-down:
	uv run alembic downgrade -1

migrate-history:
	uv run alembic history

dev:
	uv run uvicorn main:app --app-dir src --reload --host 0.0.0.0 --port 4000

start:
	uv run uvicorn main:app --app-dir src --host 0.0.0.0 --port 4000

SHELL := /bin/bash

venv:
	@echo "Run: source .venv/bin/activate"

