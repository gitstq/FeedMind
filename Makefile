.PHONY: install dev test clean build web tui

install:
	pip install -e .

dev:
	pip install -e ".[all]"

test:
	python -m pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist/ build/

build: clean
	python setup.py sdist bdist_wheel

web:
	python -m feedmind.web

tui:
	python -m feedmind.tui

lint:
	python -m ruff check feedmind/

format:
	python -m ruff format feedmind/
