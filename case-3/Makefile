.PHONY: test

test:
	uv run ruff format --check src evaluate.py typings
	uv run ruff check src evaluate.py typings
	uv run mypy src evaluate.py
	uv run pytest -c pyproject.toml -q
