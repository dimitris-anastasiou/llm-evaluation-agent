.PHONY: help install check test coverage clean

help:
	@echo "install   Sync the locked Python environment"
	@echo "check     Run Ruff, mypy and the offline tests"
	@echo "test      Run the offline tests"
	@echo "coverage  Produce terminal and HTML coverage reports"
	@echo "clean     Remove Python bytecode caches under agent and tests"

install:
	uv sync --locked

check:
	uv run --locked ruff check .
	uv run --locked mypy agent
	uv run --locked pytest

test:
	uv run --locked pytest

coverage:
	uv run --locked pytest --cov=agent --cov-branch --cov-report=term-missing --cov-report=html

clean:
	find agent tests -type d -name __pycache__ -prune -exec rm -r {} +
