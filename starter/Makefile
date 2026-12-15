.PHONY: up down logs dev test lint eval

up:      ## build and start everything: UI on http://localhost:$${UI_PORT:-8080}
	docker compose -f infra/docker-compose.yml up --build -d
down:
	docker compose -f infra/docker-compose.yml down
logs:
	docker compose -f infra/docker-compose.yml logs -f
dev:     ## backend with reload; run `npm --prefix frontend run dev` in another terminal
	uv run --directory backend uvicorn app.main:app --reload --app-dir . 
test:
	uv run pytest -q && npm --prefix frontend run typecheck
lint:
	uv run ruff check . && uv run ruff format --check .
eval:    ## the QA & Eval Engineer fills this in
	@echo "No evals yet"
