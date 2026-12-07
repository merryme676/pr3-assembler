.PHONY: lint test clean

PYTHON ?= python

lint:
	$(PYTHON) -m ruff check src tests

test:
	$(PYTHON) -m pytest -v

clean:
	rm -rf build .pytest_cache .ruff_cache
