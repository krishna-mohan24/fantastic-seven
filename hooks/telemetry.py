#!/usr/bin/env python3
"""Telemetry hook: records what the factory does in factory/telemetry/events.jsonl.

Handles SubagentStart, SubagentStop, PostToolUse and PostToolUseFailure. It only records
inside a FantasticSeven project (a folder with factory/), and it never blocks or fails a tool call.
"""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PLUGIN = "fantastic-seven:"
OUTCOMES = ("DONE", "BLOCKED", "FAILED", "PASS", "FAIL", "ANSWER", "UNKNOWN")

# USD per million tokens: (input, output, cache read). Cache writes bill at 1.25x input (5m) or 2x (1h).
# shortcut: a fixed price table, update it when Anthropic changes prices or adds models.
PRICES = {
    "claude-fable-5-2": (8.0, 40.0, 0.20),
    "claude-opus-5-5": (4.0, 20.0, 0.20),
    "claude-opus-5": (5.0, 25.0, 0.50),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10),
    "claude-sonnet-5": (2.0, 10.0, 0.20),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
}
DEFAULT_PRICE = PRICES["claude-opus-5-5"]


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def project_root(cwd: str | None) -> Path | None:
    path = Path(cwd or ".").resolve()
    for candidate in (path, *path.parents):
        if (candidate / "factory").is_dir():
            return candidate
    return None


def emit(cwd: str | None, event: dict) -> None:
    root = project_root(cwd)
    if root is None:
        return
    log = root / "factory" / "telemetry" / "events.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": now(), **event}, ensure_ascii=False) + "\n")
    refresh_dashboard(root)


def refresh_dashboard(root: Path) -> None:
    """Regenerate the dashboard only if the user has opened it once."""
    script = Path(__file__).resolve().parents[1] / "scripts" / "dashboard.py"
    if script.exists() and (root / "factory" / "dashboard.html").exists():
        subprocess.run([sys.executable, str(script), str(root), "--no-open"], capture_output=True, timeout=20)


def usage_from_transcript(path: Path) -> dict:
    """Sum token usage per model. Each API message is logged once per content block, so dedupe by message id."""
    messages: dict[str, dict] = {}
    if not path.exists():
        return {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        msg = entry.get("message") or {}
        if entry.get("type") == "assistant" and msg.get("usage"):
            messages[msg.get("id") or str(len(messages))] = msg
    totals: dict[str, dict] = {}
    for msg in messages.values():
        u, model = msg["usage"], msg.get("model", "unknown")
        t = totals.setdefault(model, {"input": 0, "output": 0, "cache_read": 0, "cache_write_5m": 0, "cache_write_1h": 0})
        t["input"] += u.get("input_tokens", 0)
        t["output"] += u.get("output_tokens", 0)
        t["cache_read"] += u.get("cache_read_input_tokens", 0)
        cc = u.get("cache_creation") or {}
        t["cache_write_1h"] += cc.get("ephemeral_1h_input_tokens", 0)
        t["cache_write_5m"] += cc.get("ephemeral_5m_input_tokens", u.get("cache_creation_input_tokens", 0) if not cc else 0)
    return totals


def cost(totals: dict) -> float:
    usd = 0.0
    for model, t in totals.items():
        inp, out, read = PRICES.get(model, DEFAULT_PRICE)
        usd += (t["input"] * inp + t["output"] * out + t["cache_read"] * read
                + t["cache_write_5m"] * inp * 1.25 + t["cache_write_1h"] * inp * 2) / 1e6
    return round(usd, 4)


def subagent_transcript(data: dict) -> Path:
    if data.get("agent_transcript_path"):
        return Path(data["agent_transcript_path"])
    session = Path(data.get("transcript_path", ""))
    return session.with_suffix("") / "subagents" / f"agent-{data.get('agent_id')}.jsonl"


def outcome_of(message: str) -> tuple[str, str]:
    text = (message or "").strip()
    for line in text.splitlines():
        word = line.strip().lstrip("*#` ").split(":")[0].split("[")[0].upper()
        if word in OUTCOMES:
            return word, line.strip()[:300]
    return "UNKNOWN_REPLY", text.splitlines()[0][:300] if text else ""


# ---- factory/state.json diffing: /build writes the checkpoint, this turns changes into events ----

def state_events(old: dict, new: dict) -> list[dict]:
    events = []
    if old.get("node") != new.get("node"):
        events.append({"type": "node", "from": old.get("node"), "to": new.get("node"), "story": new.get("story")})
    for kind in ("stories", "tasks"):
        before = old.get(kind) or {}
        for key, item in (new.get(kind) or {}).items():
            prev = before.get(key) or {}
            if prev.get("state") != item.get("state"):
                events.append({"type": kind[:-1] if kind == "tasks" else "story", "id": key,
                               "from": prev.get("state"), **item})
    seen = {q.get("id"): q for q in old.get("questions") or []}
    for q in new.get("questions") or []:
        prev = seen.get(q.get("id"))
        if prev is None:
            events.append({"type": "question_asked", **q})
        elif prev.get("answered_by") != q.get("answered_by") and q.get("answered_by"):
            events.append({"type": "question_answered", **q})
    if old.get("evals") != new.get("evals") and new.get("evals"):
        events.append({"type": "evals", **new["evals"]})
    return events


def on_state_write(data: dict, root: Path) -> None:
    state_file = root / "factory" / "state.json"
    snapshot = root / "factory" / "telemetry" / ".last-state.json"
    try:
        new = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    try:
        old = json.loads(snapshot.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    events = state_events(old, new)
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    snapshot.write_text(json.dumps(new), encoding="utf-8")
    for e in events:
        emit(str(root), e)


def gate_was_asked(root: Path, tool_use_id: str) -> bool:
    log = root / "factory" / "telemetry" / "events.jsonl"
    if not tool_use_id or not log.exists():
        return False
    return f'"tool_use_id": "{tool_use_id}"' in log.read_text(encoding="utf-8")


def handle(data: dict) -> None:
    event = data.get("hook_event_name")
    agent = data.get("agent_type") or ""
    if event == "SubagentStart" and agent.startswith(PLUGIN):
        emit(data.get("cwd"), {"type": "agent_start", "agent": agent[len(PLUGIN):], "agent_id": data.get("agent_id")})
    elif event == "SubagentStop" and agent.startswith(PLUGIN):
        outcome, summary = outcome_of(data.get("last_assistant_message", ""))
        totals = usage_from_transcript(subagent_transcript(data))
        emit(data.get("cwd"), {"type": "agent_stop", "agent": agent[len(PLUGIN):], "agent_id": data.get("agent_id"),
                               "outcome": outcome, "summary": summary, "tokens": totals, "cost_usd": cost(totals)})
    elif event in ("PostToolUse", "PostToolUseFailure"):
        root = project_root(data.get("cwd"))
        if root is None:
            return
        tool, tool_input = data.get("tool_name"), data.get("tool_input") or {}
        if tool in ("Write", "Edit", "MultiEdit") and Path(tool_input.get("file_path", "")).name == "state.json":
            on_state_write(data, root)
        elif tool == "Bash" and gate_was_asked(root, data.get("tool_use_id")):
            emit(str(root), {"type": "gate_approved", "tool_use_id": data.get("tool_use_id")})


def main() -> None:
    try:
        handle(json.load(sys.stdin))
    except Exception:  # telemetry must never break the user's session
        pass


if __name__ == "__main__":
    main()
