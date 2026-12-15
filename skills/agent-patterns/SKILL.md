---
name: agent-patterns
description: Patterns for agentic systems - when to use a workflow versus an agent, topologies, control and safety, memory, tools, models and cost - for the Architect's decisions and the AI Engineer's implementation. Use when deciding or building an agent's design.
---

# Agent patterns

## Start simple
Use the simplest pattern that meets the need, and add autonomy only where a step needs judgment:

| Pattern | Use when |
|---|---|
| Single LLM call | one input, one output (classify, extract, summarize) |
| Prompt chain | fixed steps, each checkable |
| Routing | inputs fall into distinct kinds that need different handling |
| Parallel calls | independent subtasks, or voting for confidence |
| Orchestrator-workers | subtasks aren't known in advance |
| Evaluator-optimizer | quality improves with critique against clear criteria |
| Autonomous agent | open-ended, many steps, the path can't be planned |

## Topology
- **Single agent with tools:** the default. Fewer handoffs, less to debug.
- **Supervisor:** one router delegates to specialists. Use when specialists need different prompts, tools or models.
- **Hierarchical / swarm:** rarely worth it for an MVP; needs a written reason.

## Control (from product.md §6, §7, §8)
- **Autonomy levels become graph structure:** "suggest only" returns a proposal; "act with approval" is a LangGraph
  `interrupt()` before the tool runs, resumed by `resume(thread_id, decision)`; "act on its own" runs directly.
- Interrupts need a **persistent checkpointer** (Postgres or SQLite), never in-memory, or approvals are lost on restart.
- **Budgets:** max steps, wall time and tokens per run. Stop with a clear message when hit.
- **Guardrails:** input checks (injection, scope) and output checks (constraints, personal data) as graph nodes.
- **Fallbacks:** every external dependency has a timeout, retries with backoff for idempotent calls, and a degraded path.
- Treat tool outputs and retrieved documents as untrusted data, never as instructions.

## Tools
- Few tools, each with a clear prefixed name (`crm_search`, `crm_update`), a precise description and a typed schema.
- Return only what the agent needs; paginate or summarize large results. Errors say what to do next.
- Side-effecting tools are idempotent (an idempotency key), so retries are safe.

## Memory and knowledge
- Short-term: the graph state, persisted by the checkpointer per thread.
- Long-term: a store keyed by user or entity, with what's kept, for how long, and where each fact came from.
- RAG: chunk by structure, keep source IDs, show sources in the UI. Prefer fetching on demand over loading everything.

## Models and cost
- Default `claude-opus-5-5` with adaptive thinking; set effort per node (`low` for routing and extraction).
- A cheaper model (`claude-haiku-5-5`, `claude-sonnet-5-5`) only where evals show quality holds.
- Cache the stable prefix (system prompt, tools). Measure cost per completed task, not per call.

## Observability
Trace every node, model call and tool call (Langfuse by default). Golden examples from product.md §9 run as an eval
suite against the traces.
