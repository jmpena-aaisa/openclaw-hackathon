.PHONY: build run test lint typecheck

build:
	docker build -t project_app .

run:
	docker compose run --rm app

test:
	uv run pytest -v

lint:
	uv run ruff check src

typecheck:
	uv run mypy src
