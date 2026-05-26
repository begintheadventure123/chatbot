.PHONY: install run test lint typecheck eval docker-build

install:
	pip install -e ".[dev]"

run:
	uvicorn backend.main:app --reload --host 0.0.0.0 --port 4000

test:
	pytest

lint:
	ruff check backend jobs tests

typecheck:
	mypy backend jobs

eval:
	python -m jobs.eval_runner.run_release_gate --cases-file evals/cases/smoke_cases.json

docker-build:
	docker build -t standard-chatbot:local .
