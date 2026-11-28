
.PHONY: migrate-init migrate-create migrate-up migrate-down migrate-history dev start venv redis-start redis-stop redis-restart redis-logs redis-cli redis-remove

SHELL := /bin/bash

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

venv:
	@echo "Run: source .venv/bin/activate"

# Redis
redis-start:
	@if [ -z "$$(docker ps -aq -f name=^redis$$)" ]; then \
		docker run -d --name redis -p 6379:6379 --restart unless-stopped redis:latest; \
	else \
		docker start redis; \
	fi

redis-stop:
	docker stop redis

redis-restart:
	docker restart redis

redis-logs:
	docker logs -f redis

redis-cli:
	docker exec -it redis redis-cli

redis-remove:
	docker rm -f redis
