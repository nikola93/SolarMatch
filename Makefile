PY = cd server && .venv/bin/python
MANAGE = $(PY) manage.py

.PHONY: up down psql run migrations migrate db shell superuser test check typecheck lint format

up:
	docker compose up -d

down:
	docker compose down

psql:
	docker compose exec db psql -U django solarmatch

run:
	$(MANAGE) runserver

migrations:
	$(MANAGE) makemigrations

migrate:
	$(MANAGE) migrate

db: migrations migrate

shell:
	$(MANAGE) shell

superuser:
	$(MANAGE) createsuperuser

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
