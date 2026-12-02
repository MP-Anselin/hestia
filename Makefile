PYTHON ?= .venv/bin/python
export PYTHONPATH := src

.PHONY: venv lint typecheck test check demo

venv:
	python3.12 -m venv .venv
	.venv/bin/pip install -r requirements-dev.txt

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

typecheck:
	$(PYTHON) -m mypy

test:
	$(PYTHON) -m pytest

check: lint typecheck test

demo:
	$(PYTHON) -m hestia generate
	$(PYTHON) -m hestia ingest
	$(PYTHON) -m hestia search "water bill" --user alex
