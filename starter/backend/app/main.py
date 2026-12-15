import asyncio
import json
import uuid
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.settings import settings

app = FastAPI(title="app")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"], allow_headers=["*"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    thread_id: str | None = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "mock_mode": settings.mock_mode}


async def mock_run(thread_id: str, user_input: dict) -> AsyncIterator[dict]:
    for word in f"(mock) You said: {user_input['message']}".split(" "):
        await asyncio.sleep(0.05)
        yield {"type": "token", "text": word + " "}
    yield {"type": "done"}


@app.post("/api/chat")
async def chat(body: ChatRequest, request: Request) -> StreamingResponse:
    thread_id = body.thread_id or str(uuid.uuid4())
    if settings.mock_mode:
        source = mock_run
    else:
        from agents import run as source

    async def events() -> AsyncIterator[str]:
        yield f"event: thread\ndata: {json.dumps({'thread_id': thread_id})}\n\n"
        try:
            async for event in source(thread_id, {"message": body.message}):
                if await request.is_disconnected():
                    return
                yield f"event: {event['type']}\ndata: {json.dumps(event)}\n\n"
        except Exception:  # the client gets a clean error event; details stay in the server log
            import logging

            logging.exception("run failed")
            yield f"event: error\ndata: {json.dumps({'type': 'error', 'message': 'The agent failed. Try again.'})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})
