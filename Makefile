.PHONY: run test lint

VENV ?= .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

$(VENV)/bin/activate:
	python3 -m venv $(VENV)
	$(PIP) install -U pip
	$(PIP) install -r requirements-dev.txt

run: $(VENV)/bin/activate
	DATABASE_URL=sqlite+pysqlite:///./catalog.db REQUIRE_AUTH=false \
	$(VENV)/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test: $(VENV)/bin/activate
	DATABASE_URL=sqlite+pysqlite:///:memory: REQUIRE_AUTH=false \
	$(VENV)/bin/pytest -q tests

lint: $(VENV)/bin/activate
	$(VENV)/bin/ruff check app tests scripts