"""A one-node LangGraph agent that streams Claude's reply. The AI Engineer replaces it with the designed graph."""

from collections.abc import AsyncIterator
from pathlib import Path

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

MODEL = "claude-opus-5-5"
PROMPT = (Path(__file__).parent / "prompts" / "assistant.md").read_text(encoding="utf-8")


def make_model() -> ChatAnthropic:
    # Opus 5.5: adaptive thinking, explicit effort, no temperature. The key comes from ANTHROPIC_API_KEY.
    return ChatAnthropic(model=MODEL, max_tokens=4096, thinking={"type": "adaptive"}, effort="medium")


async def assistant(state: MessagesState) -> dict:
    reply = await make_model().ainvoke([SystemMessage(PROMPT), *state["messages"]])
    return {"messages": [reply]}


builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_edge(START, "assistant")
builder.add_edge("assistant", END)
# shortcut: in-memory checkpointer loses threads on restart; replace with a Postgres/SQLite saver per the decisions.
graph = builder.compile(checkpointer=InMemorySaver())


def _text(chunk) -> str:
    content = chunk.content
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") for part in content if isinstance(part, dict) and part.get("type") == "text")


async def run(thread_id: str, user_input: dict) -> AsyncIterator[dict]:
    """Stream events for one turn: {"type": "token", "text": ...} then {"type": "done"}."""
    config = {"configurable": {"thread_id": thread_id}}
    message = HumanMessage(user_input["message"])
    async for chunk, _meta in graph.astream({"messages": [message]}, config, stream_mode="messages"):
        if text := _text(chunk):
            yield {"type": "token", "text": text}
    yield {"type": "done"}


async def resume(thread_id: str, decision: dict) -> AsyncIterator[dict]:
    """Resume a run paused at an approval interrupt. The starter graph has none yet."""
    raise NotImplementedError("No approval interrupts in the starter graph")
    yield  # pragma: no cover
