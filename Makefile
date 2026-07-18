.PHONY: setup dev test lint typecheck format seed
setup:
	python3 -m venv .venv
	. .venv/bin/activate && python -m pip install -e '.[dev]'
	cd frontend && npm install
	cp -n .env.example .env || true
dev:
	docker compose up --build
test:
	. .venv/bin/activate && pytest
	cd frontend && npm run test -- --run
lint:
	. .venv/bin/activate && ruff check backend packages tests
	cd frontend && npm run lint
typecheck:
	. .venv/bin/activate && mypy backend packages
	cd frontend && npm run typecheck
format:
	. .venv/bin/activate && ruff format --check backend packages tests
	cd frontend && npm run format:check
seed:
	. .venv/bin/activate && python -m backend.seed
