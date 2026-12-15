# Starter app

The tested skeleton every FantasticSeven project starts from. The builder agents extend it according to the
decisions in `factory/`.

```
make up      # UI on http://localhost:8080, API on :8000 (mock mode by default; change with UI_PORT / API_PORT)
make test    # backend tests and frontend type check
make lint
```

- `agents/`: the agent core (LangGraph + Claude), reached only through `run()` and `resume()`.
- `backend/`: FastAPI; `POST /api/chat` streams server-sent events; `MOCK_MODE=true` streams canned events.
- `frontend/`: React + Vite + TypeScript chat that renders the stream, with a stop button.
- `infra/`: Dockerfiles (non-root), compose, nginx. Ports bind to localhost.
- `.github/workflows/`: CI (naming, gitleaks, lint, tests, build, images) and a manual-only deploy.

For real replies: copy `.env.example` to `.env`, set `MOCK_MODE=false` and `ANTHROPIC_API_KEY`, then `make up`.
Install the secret-scanning hook once with `pre-commit install`.
