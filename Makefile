PY = cd server && .venv/bin/python
MANAGE = $(PY) manage.py

.PHONY: up down psql run migrations migrate db seed shell test check typecheck lint format

up:
	docker compose up -d

down:
	docker compose down

psql:
	docker compose exec db sh -c 'psql -U "$$POSTGRES_USER" "$$POSTGRES_DB"'

run:
	$(MANAGE) runserver

migrations:
	$(MANAGE) makemigrations

migrate:
	$(MANAGE) migrate

db: migrations migrate

seed:
	$(MANAGE) seed

shell:
	$(MANAGE) shell

test:
	$(PY) -m pytest

check:
	$(MANAGE) makemigrations --check --dry-run

typecheck:
	$(PY) -m mypy

lint:
	$(PY) -m ruff check

format:
	$(PY) -m ruff format
