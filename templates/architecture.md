---
status: draft            # draft | approved. /build refuses to start until the user approves.
approved_by:
approved_on:
---

# Architecture: <name>

Every section points to its decision records in `factory/adr/`.

## System context (C4 level 1)
```mermaid
flowchart LR
  user([User]) --> app[<System>]
  app --> ext[(External system)]
```

## Containers (C4 level 2)
```mermaid
flowchart LR
  ui[frontend/ React] -->|SSE| api[backend/ FastAPI]
  api -->|run / resume| core[agents/ LangGraph]
  core --> llm[(Claude)]
  api --> db[(Database)]
```

## Agent graph
```mermaid
flowchart TD
  start([start]) --> node1[<node>] --> done([end])
```

### State schema
| Field | Type | Written by | Notes |
|---|---|---|---|

### Contract between agents/ and backend/
```python
async def run(thread_id: str, input: dict) -> AsyncIterator[Event]: ...
async def resume(thread_id: str, decision: dict) -> AsyncIterator[Event]: ...
```

## API contract
| Method | Path | Purpose | Story |
|---|---|---|---|
| GET | /health | liveness | — |

**Stream events** (to the UI)
| Event | Payload | Shown as |
|---|---|---|

## UI components
| Screen or component | Story | Generated UI? |
|---|---|---|

## Data model
```mermaid
erDiagram
  ENTITY { string id }
```

## Traceability
Every item from product.md maps to at least one decision and one component.

| product.md item | Decision(s) | Component(s) |
|---|---|---|
| s01 (must) | 001 | agents/…, backend/… |

**Gaps:** <none, or the list reported to the user>
