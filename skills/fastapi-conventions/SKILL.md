---
name: fastapi-conventions
description: FantasticSeven backend conventions - FastAPI project layout, async rules, SSE/AG-UI streaming, SQLAlchemy and Alembic, settings, adapters with mocks, errors and tests. Use when writing code in backend/.
---

# FastAPI conventions

- **Tooling:** `uv` for packages (pinned in `uv.lock`), `ruff` for lint and format, Python 3.12+.
- **Layout by feature:** `backend/app/<feature>/{router.py,schemas.py,service.py,models.py}`; `app/main.py` wires
  routers; `app/core/` for settings, db, errors.
- **Async rules:** `async def` routes only when they await I/O; call blocking SDKs with `run_in_threadpool`.
- **Settings:** one `pydantic-settings` class reading env vars; `.env.example` lists every variable with a comment.
- **Database:** SQLAlchemy 2.0 async sessions per request; Alembic migrations for every schema change; never
  `create_all` outside tests.
- **Streaming:** `StreamingResponse` with `text/event-stream`; a heartbeat comment every 15 s; stop the run when the
  client disconnects (`await request.is_disconnected()`); event names follow the API contract.
- **Agent contract:** call `agents.run(thread_id, input)` and `agents.resume(thread_id, decision)`; in mock mode, an
  adapter yields canned events with the same shape.
- **Adapters:** one interface per external system with `real` and `mock` implementations chosen by settings.
- **Errors:** one handler returns `{"error": {"code", "message"}}`; validate every input with Pydantic.
- **Seed:** `python -m app.seed` is idempotent (upserts).
- **Tests:** `pytest` with `httpx.AsyncClient`; only the must-haves from your brief.
