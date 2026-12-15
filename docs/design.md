# FantasticSeven: design

> Seven AI agents that take your idea to a shipped agentic app.

## What it is

FantasticSeven is an open-source software factory. It's a Claude Code plugin with a team of seven agents that turns a business problem into an end-to-end **agentic AI solution**: a full-stack app with an engaging UI built around a real agent core.

It's general-purpose. It works for any business domain and any greenfield project, from a weekend side project to a client prototype.

### Principles

- **The user decides.** The agents discover, propose and build. Every product and architecture decision is the user's, and it's recorded in writing.
- **Ask, don't assume.** If something isn't written down, the agents ask. They don't guess.
- **One source of truth.** `product.md` owns the business truth. The decision records own the technical truth.
- **Nothing live changes without the user.** Pushes, infrastructure changes, deploys, migrations and secrets each need the user's explicit "go". A hook enforces this.
- **Few, important tests.** Each builder writes only the tests that must exist. QA covers everything wider.

### Default stack for generated apps

| Layer | Default |
|---|---|
| Agents | LangChain + LangGraph, Claude via `langchain-anthropic` (default model `claude-opus-5-5`) |
| Backend | Python, FastAPI, SQLAlchemy 2.0 async, Alembic, pydantic-settings, `uv`, `ruff` |
| Frontend | React, Vite, TypeScript, CopilotKit (AG-UI over SSE); any styling or motion library |
| Infra | Docker, docker compose, Terraform, GitHub Actions (OIDC), gitleaks |
| Observability | LangSmith or Langfuse tracing |

The Architect can change any of these. Each change needs a decision record that gives the reason.

## How it works

```mermaid
flowchart LR
  U((User)) <--> PO["/product<br/>Product Owner"]
  PO -->|product.md approved| AR["/architect<br/>Architect"]
  U <--> AR
  AR -->|architecture approved| B["/build"]
  B --> DV1[DevOps: local env]
  DV1 --> P[AI Engineer + Backend + UI/UX<br/>in parallel]
  P --> QA[QA & Eval]
  QA -->|failures| P
  QA -->|green| ACC[Product Owner acceptance]
  ACC --> REL[Release summary]
  REL -->|user's go| DV2[DevOps: deploy]
  DV2 --> DOC[Product Owner: README, pitch, demo]
```

1. **`/product "<problem>"`**: the user and the Product Owner work out the product. The result is an approved `factory/product.md`.
2. **`/architect`**: the user and the Architect make every technical decision. The result is the decision records, `architecture.md` and `plan.md`, all approved.
3. **`/build`**: the five builder agents build, test and (after the user's go) deploy the app.
4. **`/change "<request>"`**: changes the product mid-build. Only the affected work runs again.

`/product` and `/architect` run in the main Claude Code session because they're conversations with the user. Claude Code subagents can't talk to the user, and they can't start other subagents.

## The agents

| # | Agent | Role |
|---|---|---|
| 1 | Product Owner | Owns the product: problem, users, domain, requirements, demo story. Also writes the README and pitch |
| 2 | Architect | Works through every technical decision with the user and writes the blueprint |
| 3 | AI Engineer | Agents, prompts, tools/MCP, memory/RAG, guardrails |
| 4 | Backend Engineer | API, data layer, integrations, demo data |
| 5 | UI/UX Engineer | UX design and the frontend: screens for using and controlling the agents |
| 6 | QA & Eval Engineer | Tests and evals; sends work back until it works |
| 7 | DevOps Engineer | Infrastructure as code, containers, CI/CD, secrets, deploy |

### 1. Product Owner

The single source of truth for the business use case.

- **Mode:** a discovery conversation, run with `/product "<problem>"` in the main session. It runs first, before any other agent.
- **How it works:**
  - It asks one question at a time and proposes answers the user can correct.
  - It may research the domain on the web and offer researched options.
  - Nothing becomes product truth until the user confirms it.
- **It covers *what* and *why*, never *how*.** Technology choices belong to the Architect.
- **What it owns:** `factory/product.md`, which follows a completeness checklist:
  1. The problem and why it matters.
  2. Users and personas, and the job each one is trying to get done.
  3. Domain knowledge: glossary, business rules, example data.
  4. **Why agentic:** for each job, whether it truly needs an agent or a plain workflow or rule is enough.
  5. User stories, sliced small, with Given/When/Then acceptance criteria and a MoSCoW priority (must, should, could, won't). The priorities map to MVP, stretch and out of scope.
  6. **Autonomy level for each agent action:** suggest only / act with the user's approval / act on its own.
  7. **Behavioral constraints:** what the solution must never do, whatever it is asked.
  8. **Failure modes:** for each one, the user impact, severity, how it's detected, and the fallback or escalation.
  9. **Eval criteria, set before the build:** 10–20 golden examples (an input and the expected behavior) with binary pass/fail, plus launch thresholds.
  10. **Non-functional targets:** latency, cost per task, data sensitivity and privacy.
  11. Success metrics, and **stakeholder fit**: who judges success and what they care about most.
  12. The demo story: a 3-minute narrative with its "wow" moment.
  13. Constraints: external rules, compliance, time, data limits.
  14. An assumptions log and open questions. Each item is marked confirmed or assumed.
- **Approval gate:** `product.md` can be marked `status: approved` only when every checklist item is confirmed or explicitly marked "not applicable". The Architect won't start without that mark.
- **Change control:** `product.md` keeps a changelog. A change after approval names the affected stories, so `/build` knows which work to redo.
- **During the build:** it answers product questions from `product.md`. Anything the file doesn't cover goes to the user, and every answer is added to `product.md`.
- **After the build:**
  - An acceptance review: each story is marked pass or fail against its acceptance criteria, using the QA report.
  - It writes the README, the pitch and the demo script.

### 2. Architect

Works through every technical decision with the user.

- **Mode:** a technical discussion, run with `/architect` in the main session. It starts only once `product.md` is approved.
- **It reads `product.md` and never changes it.** Product questions go to the Product Owner.
- **For each area of the checklist, it:**
  1. explains what `product.md` implies for that area
  2. gives 2–3 options with pros and cons
  3. recommends one
  4. waits for the user to decide
  5. records the decision

  It skips an area only when the user says it doesn't apply.
- **Checklist of areas:**
  1. **Workflow or agent, for each job.** Use the simplest pattern that works: prompt chain, routing, parallel calls, orchestrator-workers, evaluator-optimizer, or an autonomous agent.
  2. **Agent topology.** Single, supervisor, swarm or hierarchical; roles, personas and handoffs.
  3. **Framework and stack.** LangGraph by default. Switching needs a written reason.
  4. **Models.** The Claude model for each role, routing, and token and cost budgets.
  5. **Tools and integrations.** Typed contracts, permissions per agent, safe retries, MCP, real or mocked systems.
  6. **Knowledge and memory.** RAG or a knowledge graph; memory scope, how long memory is kept, and where each fact came from.
  7. **Control.** Autonomy levels become human-approval points. Also guardrails, step and time budgets, stop conditions, circuit breakers, and a fallback for each dependency.
  8. **Data and state.** The data model, storage, and the graph's state schema.
  9. **API contract.** Endpoints, the streaming protocol, and the UI events.
  10. **UI architecture.** Screens, components, generated UI; voice or multimodal if needed.
  11. **Security and privacy.** Authentication, secrets, handling of personal data.
  12. **Observability and evals.** Tracing and replay; an eval harness for the golden examples.
  13. **Cost and latency.** Meeting the non-functional targets.
  14. **Infrastructure and deploy.** Cloud target, IaC tool, environments, CI/CD.
  15. **Engineering conventions.** Repo structure, coding standards, test rules: the "constitution" every builder follows.
- **Traceability check before sign-off.** Each of these in `product.md` must map to at least one decision and one component:
  - every "must" story
  - every constraint
  - every failure mode
  - every autonomy level
  - every non-functional target

  Anything that doesn't map is reported to the user.
- **Outputs:**
  - `factory/adr/NNN-<title>.md`: one per decision, in the [MADR](https://adr.github.io/madr) format.
  - `factory/architecture.md`: C4 context and container diagrams (Mermaid), the agent graph, the state schema, the API contract, and the UI components.
  - `factory/plan.md`: small, testable tasks. Each has an owner, the story it serves, an acceptance test, its dependencies, and whether it can run in parallel.
- **Approval gate:** `/build` refuses to start until the user marks the architecture approved.
- **During the build:** it answers technical questions from the decision records. A question the records don't cover goes to the user and becomes a new record.
- **Change control:** an old decision record is marked "superseded", never edited, and the affected tasks are flagged.

### 3. AI Engineer

Builds the agent core.

- **Mode:** an autonomous subagent that runs the tasks marked owner `ai`. It reads `product.md`, the decision records and `architecture.md`, and never decides product or architecture itself.
- **What it owns** (the top-level `agents/` folder, its own Python package that the backend imports):
  1. The agent graph: nodes, edges and the state schema, exactly as in `architecture.md`.
  2. Prompts and personas, kept as versioned files (`prompts/<agent>.md`), never buried in code.
  3. Tools: typed schemas, actionable errors, short responses; safe to retry where they have side effects.
  4. MCP clients and servers.
  5. Memory: a persistent checkpointer and long-term store, never in-memory only.
  6. RAG and knowledge-graph indexing and retrieval.
  7. Model routing, guardrail nodes, human-approval interrupts, step/time/token budgets, and a fallback for each dependency.
  8. Tracing on every agent and tool call.
- **Contract with the backend:** a small Python interface defined in `architecture.md`, such as `run(thread_id, input)` (which streams events) and `resume(thread_id, decision)`. This contract lets the AI Engineer and the Backend Engineer build in parallel.
- **Engineering rules:**
  - Use a fixed workflow where the steps are known, and an agent only where it must choose.
  - Keep context minimal and high-signal, and fetch information just in time.
  - Few tools, with prefixed names (for example `crm_search`), precise descriptions, and only the data the agent needs.
  - Current Claude model IDs and API rules; pinned library versions.
- **Must-only tests:**
  1. One smoke test per "must" story: its golden path runs end to end against the real model.
  2. If there are approval steps: the interrupt survives a restart and the run resumes.
  3. Unit tests only for tools with business logic or side effects.
- **Handoff:** `factory/handoff/ai.md`, with the agent graph (Mermaid), the tool catalog, the prompt list and known limitations.

### 4. Backend Engineer

Builds the FastAPI app around the agent core.

- **Mode:** an autonomous subagent that runs the tasks marked owner `backend`.
- **What it owns:**
  1. The API contract: run and stream a conversation, approve or reject a paused step, history, uploads, and domain endpoints. It publishes OpenAPI as the contract for the UI.
  2. Streaming: AG-UI over SSE (or plain SSE), with heartbeats, and the run is cancelled when the client disconnects.
  3. The data layer: SQLAlchemy 2.0 async with Alembic migrations, on SQLite or Postgres.
  4. Configuration through `pydantic-settings`, plus a complete `.env.example`.
  5. An adapter for each external system, with mocks behind the same interface, so switching between mock and real is a configuration change.
  6. Demo data: realistic synthetic seed data and the RAG documents. The seed command can run repeatedly without creating duplicates.
  7. The basics: input validation, consistent errors, CORS, authentication if decided, and `/health`.
- **Unblocks the UI early.** It ships a **mock mode** first, with working endpoints that stream canned agent events. It swaps in the real agents once they're ready.
- **Rules:**
  - `uv` and `ruff`, code laid out by feature, pinned versions.
  - Routes are `async` only for async I/O; blocking SDKs run in a thread pool.
- **Must-only tests:**
  1. One API test per must-story endpoint.
  2. A stream test: events arrive in order, and an approval resumes the run.
  3. The seed command runs twice without errors.
- **Handoff:** `factory/handoff/backend.md`, with the endpoints, the OpenAPI link, the environment variables, the seed commands and a data-model diagram.

### 5. UI/UX Engineer

A senior UX designer and a senior frontend developer in one. Its goal is the most engaging UI possible, with every screen looking elegant.

- **Mode:** an autonomous subagent that runs the tasks marked owner `ui`. It decides the visual direction itself and builds the whole UI. There's no design-review step; the user adjusts the UI after it's built.
- **Design first:**
  1. User flows and information architecture for each journey in `product.md`, so every screen has one clear goal.
  2. Visual direction: palette, typography and mood.
  3. A design system: tokens for color, type and spacing, components, and motion rules (micro-interactions, transitions, streaming animations).
- **What it builds:**
  1. **Screens for each user journey.** The demo journey comes first and is polished.
  2. **Transparency.** A live activity timeline with plain-language status instead of spinners. RAG answers show their sources. Before acting, the UI previews what the agent intends to do.
  3. **Control.** An approval card for every "act with approval" action, showing what will happen, why, and the impact, with approve / edit / reject. A stop button that is always visible.
  4. **Generated UI.** Cards, tables, charts and forms that agents can render.
  5. **Voice or multimodal,** only if decided.
  6. **Every state:** loading, empty, error, reconnecting. Responsive and accessible: keyboard use, contrast, ARIA labels.
- **Frontend engineering:**
  - Component structure, state management, data fetching and caching, streaming handling.
  - A typed API client generated from OpenAPI, and error boundaries.
  - Code splitting, and a Lighthouse score of 90 or higher.
- **Tools:** no restriction on styling (for example Tailwind, shadcn/ui, Radix, Framer Motion, chart and icon libraries). Each choice is recorded in its handoff.
- **Self-review:** it screenshots each screen and refines it until the screen passes a checklist:
  - hierarchy, spacing and alignment
  - contrast and consistency
  - every state (loading, empty, error)
  - the demo's "wow" moment
- **Builds against mock mode from the start,** then switches to the real backend.
- **Must-only tests:**
  1. One Playwright end-to-end test per must-story journey, including the approval flow.
  2. The type check and the production build pass.
- **Handoff:** `factory/handoff/ui.md`, with a screenshot of each screen, the routes and components, and the libraries chosen.

### 6. QA & Eval Engineer

An independent checker. It never fixes code.

- **Mode:** an autonomous subagent that runs after each story is delivered, and again as a final full pass on the integrated app.
- **Fix loop:** each failure goes back to the owning agent with steps to reproduce it. After 3 failed rounds on the same issue, the issue goes to the user.
- **What it owns:**
  1. **The eval suite,** built from the golden examples.
     - It grades the outcome, and checks the path only for hard rules (for example, that approval happened before a risky action).
     - It uses code checks first. Where code can't judge, an LLM judge (Haiku or Sonnet) applies a binary pass/fail rubric, and QA spot-checks the judge against transcripts.
  2. **Consistency:** each must example runs 3 times and must pass all 3 (pass^3).
  3. **Safety tests:** about 5–10 attacks:
     - each "must never do" rule from `product.md`
     - prompt injection, including through RAG documents and tool outputs
     - personal-data leaks
     - out-of-scope requests
  4. **Failure-mode tests:** it simulates each failure from `product.md` and checks that the fallback works.
  5. **Non-functional checks:** latency and cost per task, measured from traces against the targets.
  6. **The demo-script run:** the full demo, end to end, with Playwright.
- **It never changes thresholds or product truth.** If a threshold looks unreachable, the question goes to the user through the Product Owner.
- **Outputs:**
  - `make eval`
  - `factory/qa-report.md`: pass/fail per story, scores against thresholds, pass^3, latency and cost, open bugs.
- **Gate:** a deploy isn't offered until QA is green.

### 7. DevOps Engineer

Owns everything from containers to the live URL.

- **Mode:** an autonomous subagent that runs twice:
  1. **At the start:** it sets up the local environment.
  2. **At the end:** it prepares the release and deploys after the user's go.
- **What it owns:**
  1. **Containers:** small, multi-stage Dockerfiles that run as a non-root user and use pinned versions.
  2. **The local environment:** `docker compose` with the app and its stores, started with `make up`.
  3. **IaC:** Terraform by default, as modules for the chosen cloud:
     - Cloud Run
     - Azure Container Apps
     - AWS App Runner or ECS
     - Render or Railway

     The modules cover compute, the database, secrets, storage, and domain/TLS. State is kept remotely with locking.
  4. **Secrets:** never in the repo or in images. Locally they live in a git-ignored `.env`. In the cloud they live in the provider's secrets manager and are injected at runtime.
  5. **CI/CD with GitHub Actions:**
     - **Automatic on a pull request or push:** lint, the must-have tests, gitleaks, `terraform plan`.
     - **Manual only:** `terraform apply` and deploy, through a `workflow_dispatch` workflow and a protected environment with the user as the required approver.
     - Cloud login uses OIDC, so there are no long-lived keys.
  6. **Secret scanning:** gitleaks runs in CI, where the build fails on a leaked secret, and as a pre-commit hook.
  7. **Observability:** tracing keys, health checks and central logs.
  8. **Smoke test after each deploy:** `/health` plus one golden path. If it fails, DevOps reports the reason (logs, the failing check, the likely cause) and asks the user whether to roll back or fix forward. It never rolls back on its own.
  9. **Cost control:**
     - the smallest instance sizes, and scale to zero where possible
     - a budget alert
     - `make destroy` to tear everything down
- **Deploy fallback:** if the chosen cloud keeps failing, it offers a tested Render or Railway recipe instead.
- **Must-only checks:**
  - `terraform validate` and `plan` run clean
  - the smoke test passes
- **Handoff:** `factory/handoff/devops.md`, with:
  - the live URL
  - how to deploy and roll back
  - the environment variables and secrets
  - an infrastructure diagram
  - how to tear everything down

## The `/build` orchestrator

`/build` is a command, not an agent. It runs in the main session, so it can ask the user questions directly. It refuses to start unless both `product.md` and the architecture are approved.

**Phases:**

0. **Setup.** DevOps runs the local environment, and the Backend ships its mock-mode API.
1. **Build, one story branch at a time.** For each story, `/build` creates its branch (see [Git conventions](#git-conventions)). The AI Engineer, the Backend and the UI/UX Engineer then work on that story's tasks in parallel.
   - Each owns separate folders (`agents/`, `backend/`, `frontend/`; DevOps owns `infra/`), so they don't overwrite each other.
   - The agents don't commit. At the end of the story, `/build` commits the work one layer at a time, in order (see [Commits](#commits)).
2. **QA per story.** When all of a story's tasks are done, QA tests the branch. Failures loop back to the owner, up to 3 rounds. When QA is green, `/build` prepares the PR with its review guide.
3. **Integration.** The mock is swapped for the real agents, and QA does a final full pass.
4. **Product acceptance.** The Product Owner reviews each story as pass or fail.
5. **Release.** Only after QA is green: DevOps prepares a release summary, the user gives their go, the deploy runs, and the smoke test runs.
6. **Docs.** The Product Owner writes the README, the pitch and the demo script.

**How a blocked agent gets answers:**

1. The agent stops and returns `BLOCKED: <question>`.
2. `/build` sends the question to the Product Owner (product questions) or the Architect (technical questions). They answer from their documents.
3. If the documents don't cover it, `/build` asks the user, and the answer is recorded in `product.md` or a new decision record.
4. The agent continues from where it stopped.

**State and progress:**

- **Status board:** `factory/status.md` lists every task with its owner, status and blockers, for the user to read. The machine checkpoint is `factory/state.json` (below).
- **Resuming:** `/build resume` continues after any interruption.
- **Progress updates:** a short update at the end of each phase. Otherwise the user is interrupted only for blocking questions.

**Changes during a build: `/change "<request>"`**

1. The Product Owner updates `product.md` with the user.
2. The Architect checks which decisions and tasks are affected.
3. Only those tasks run again.

**Models:** every agent uses Claude Opus 5.5 by default. Each agent's model can be changed in its own file; Sonnet 5.5 is a cheaper option for the Backend, QA and DevOps.

### How agents are run and routed

Claude Code allows only one level of agents: subagents can't start other subagents, and they can't talk to the user. So `/build` is the single conductor in the main session, and every agent reports back to it.

- **Task routing:** each task in `plan.md` has an `owner`, which maps to one agent: `ai` → ai-engineer, `backend` → backend-engineer, `ui` → ui-ux-engineer, `qa` → qa-eval-engineer, `devops` → devops-engineer. Ready tasks (all dependencies done) with different owners are started in parallel. Tasks with the same owner run one after another.
- **The brief:** each agent starts with an empty context, so the files are its memory. The brief names:
  - the task ID, its story and its acceptance test
  - which documents to read
  - the one folder the agent may write to
  - the branch and the conventions to follow

### The return contract

Every agent's final message is exactly one of:

| Reply | Meaning |
|---|---|
| `DONE: <task-id>` | Done. Followed by a short summary and the files changed |
| `BLOCKED[product\|tech]: <question>` | Needs an answer. The agent first saves a work-in-progress note in `factory/handoff/` |
| `FAILED: <reason>` | An error the agent can't fix |

QA replies `PASS`, or `FAIL` with a list of failures, each with an owner and steps to reproduce it. The Product Owner and the Architect, in answer mode, reply `ANSWER: …` (quoting the source line) or `UNKNOWN`. `/build` routes only on these replies, never on the agents' reasoning.

### Commits

`/build` is the only process that commits and the only one that writes `status.md` and `state.json`. This keeps parallel agents from colliding in git and gives the layer-ordered commits the conventions require. When a story's tasks are done, `/build` commits each layer in turn (agents, backend, frontend, tests), each commit with its type emoji.

### The build state graph

`/build` follows a fixed state graph, in the same spirit as a LangGraph graph, but run by the plugin itself. The nodes are fixed, the transitions are set by the return contract, and the state is saved after every step.

```mermaid
flowchart TD
  S([start]) --> G{docs approved?}
  G -- no --> X([stop: run /product or /architect])
  G -- yes --> SET[setup: local env + mock API]
  SET --> PICK[pick next story]
  PICK --> BUILD[build: agents in parallel]
  BUILD -- all DONE --> QA[QA tests the branch]
  QA -- PASS --> PR[PR ready, with review guide]
  PR --> PICK
  QA -- FAIL --> FIX[route each failure to its owner]
  FIX -- round ≤ 3 --> QA
  FIX -- round > 3 --> ASK[ask the user]
  BUILD -- BLOCKED --> Q[Product Owner / Architect answer]
  Q -- UNKNOWN --> ASK
  Q -- ANSWER --> BUILD
  ASK --> BUILD
  PICK -- no stories left --> INT[integrate + final QA]
  INT --> ACC[Product Owner acceptance]
  ACC --> REL[release summary]
  REL -- user's go --> DEP[deploy + smoke test]
  DEP -- fails --> ASK2[ask the user: roll back or fix forward]
  DEP -- passes --> DOC[README, pitch, demo] --> E([done])
```

- **Checkpoint:** `factory/state.json` holds the current node and story, each story's state and QA rounds, each task's owner and state, the questions with their answers, and the latest eval scores. `/build` rewrites it after every step, and `/build resume` re-enters at the saved node. It's plain JSON so the telemetry hooks can read it with no extra libraries.
- **Interrupts:** the "ask the user" nodes are the only places `/build` stops for the user.
- **Logging:** every move from one node to another is written to the telemetry log, which is what lets the dashboard show the live graph.

## Observability: `/dashboard`

Users can see what the factory is doing and what it costs, with no setup and no external account.

### What's recorded

Events are appended to `factory/telemetry/events.jsonl`, one JSON object per line.

| Source | Events |
|---|---|
| Plugin hooks (`SubagentStart`, `SubagentStop`) | agent start and stop, duration, outcome (taken from the agent's final reply), and token usage (read from the agent's own transcript) |
| `PreToolUse` guard hook | every gated action, and whether the user approved it |
| `/build`, through `state.json` (a hook turns each change into events) | moves between graph nodes, task routing, questions and who answered them, QA rounds and results, eval scores, PR-ready events |

Cost is computed from the token counts and a price table in the plugin. The token counts come from the agents' logs, so the figures are estimates and can differ from the bill.

### The dashboard

`/dashboard` generates `factory/dashboard.html`, a single self-contained page with no server, and opens it. While `/build` is running, the hooks regenerate the page and it reloads itself. It shows:

- **Headline numbers:** total cost, tokens, elapsed time, stories done, QA pass rate, open questions.
- **The live state graph,** with the current node highlighted.
- **An agent timeline:** when each agent ran, and its outcome.
- **Cost and tokens** by agent and by story.
- **Quality:** QA rounds per story, eval scores against thresholds, pass^3.
- **The questions log:** each question, who answered it, and how long the agent waited.
- **The gates log:** each gated action, with the user's approval or decline.

## Observability: `/observability`

`/dashboard` answers "what is the factory doing?". `/observability` adds Claude Code's own OpenTelemetry export, viewed in a local Grafana stack, for everything around it: every session's cost, tokens and models, tool calls and failures, permission decisions, API errors, and traces.

- **The stack:** one container, `grafana/otel-lgtm` (OTel collector, Prometheus, Loki, Tempo and Grafana), started with `docker compose`. Ports bind to localhost only, and data persists in a Docker volume. A prebuilt dashboard, *FantasticSeven · Claude Code*, is provisioned on start.
- **Signals:** metrics go to Prometheus (`claude_code_cost_usage_USD_total`, `claude_code_token_usage_tokens_total`, sessions, active time), events go to Loki (`tool_result`, `tool_decision`, `api_request`, `api_error` and more), and traces go to Tempo (one per interaction, with model-request and tool spans; traces are a Claude Code beta).
- **Turning it on:** Claude Code reads the OTel variables only from user, shell or managed settings, never from a project's settings. So `/observability` explains what will change and **asks before writing** to `~/.claude/settings.json`. It writes a backup first, refuses to overwrite an existing different backend, and `/observability off` removes only what it added. Prompt and tool content stay redacted.
- **Why both views:** Claude Code reports agents from non-official plugins as `custom`, so the per-agent and per-story cost of the FantasticSeven agents comes from `/dashboard`, which reads the agents' transcripts. Grafana covers the totals and everything outside the build.
- **Generated apps:** the apps the factory builds are traced with Langfuse (or LangSmith, if the Architect decides so), set up by the DevOps Engineer. That's separate from the factory's own observability.

### Future: headless mode

A LangGraph + Claude Agent SDK runner for CI or server runs. It would use API-key billing, so it's not the default.

## Git conventions

These rules apply to the FantasticSeven repo itself and to every project it generates. Every agent follows them, and CI checks them.

### Branches: `<type>/<scope>-<short-description>`

- Lowercase words joined with hyphens, 50 characters at most, plain text only (no emojis).
- **Type:** one of the eight types below.
- **Scope:** the area the change touches:
  - in a generated project: `agents`, `backend`, `frontend` or `infra`, or a story ID such as `s03`
  - in FantasticSeven itself: `plugin` or `factory`
- Examples: `feat/agents-supervisor-graph`, `fix/backend-stream-timeout`, `test/agents-golden-evals`, `infra/cloudrun-terraform`, `feat/s03-triage-inbox`.

### Commits and PR titles: `<emoji> <type>(<scope>): <summary>`

The emoji for each type is fixed (from [gitmoji](https://gitmoji.dev)):

| Emoji | Type | Use for |
|---|---|---|
| ✨ | `feat` | a new capability |
| 🐛 | `fix` | a bug fix |
| ✅ | `test` | tests and evals only |
| 🏗️ | `infra` | Terraform, Docker, cloud |
| 👷 | `ci` | pipelines |
| 📝 | `docs` | documentation |
| ♻️ | `refactor` | a code change with no change in behavior |
| 🔧 | `chore` | dependencies and configuration |

Example: `✨ feat(agents): add supervisor graph with approval interrupt`.

The summary is in the imperative mood ("add", not "added") and has no trailing period. PRs are squash-merged, so the history of `main` reads as one line per PR.

### Branch strategy for generated projects

1. **One branch per story**, sliced thin and end to end, for example `feat/s03-triage-inbox`. Each PR is one feature the user can demo.
2. **Commits in layer order:** agents, then backend, then frontend, then tests. A reviewer can read the PR one layer at a time, commit by commit.
3. **Small PRs:** about 400 changed lines at most, not counting lock files and generated code. If a story would go over, the Product Owner splits it into smaller stories.
4. **The PR is opened only after QA is green.** Its description follows the PR template (below).
5. **Work that isn't a story gets its own small branch**, for example `infra/cloudrun-terraform`, `ci/gitleaks` or `chore/backend-deps`.

### The PR template

Every PR description contains:
- **What and why:** two or three sentences.
- **Serves:** the story ID and any decision records.
- **Review guide:** what to look at first, plus a table of the changes in each layer.
- **Evidence:** the tests added or run, the eval results, and screenshots of any UI change.
- **Checklist:** must-have tests pass, gitleaks is clean, no secrets were added.

### Enforcement

- A CI check rejects any branch name or PR title that doesn't follow these rules.
- `main` is protected: no direct pushes, and each branch is deleted after it's merged.

## User control

Nothing that changes a shared or live environment runs automatically. A `PreToolUse` hook **always asks the user first**, whatever an agent's prompt says, for:

1. `git push`
2. `terraform apply`, or any other infrastructure change
3. deploys to any cloud environment
4. migrations against a deployed database
5. creating or changing cloud secrets
6. `terraform destroy` / `make destroy`

**Before a deploy:**

1. QA is green (`qa-report.md`). Without that, a deploy isn't offered.
2. The user reads the **release summary**, then gives an explicit go. The summary covers:
   - what changed (commits and stories)
   - the image tags
   - the `terraform plan` diff
   - the QA status
   - the cost impact

## Generated project files

```
factory/
  product.md         # product truth (Product Owner)
  adr/NNN-*.md       # decision records (Architect)
  architecture.md    # C4 diagrams, agent graph, API contract
  plan.md            # tasks with owners and acceptance tests
  status.md          # build board, for the user to read
  state.json         # state-graph checkpoint (machine-readable)
  telemetry/         # events.jsonl
  dashboard.html     # generated by /dashboard
  qa-report.md       # QA & Eval results
  handoff/*.md       # one per builder
agents/            # agent core: graphs, prompts, tools, memory, RAG (AI Engineer)
backend/           # FastAPI app; calls agents/ through the run()/resume() contract (Backend Engineer)
frontend/          # React UI (UI/UX Engineer)
infra/             # Terraform, Docker, compose (DevOps Engineer)
.github/workflows/ # CI/CD (DevOps Engineer)
```

## Packaging

FantasticSeven is one GitHub repo that is both a **Claude Code plugin** and its own **marketplace**:

```
/plugin marketplace add <owner>/fantastic-seven
/plugin install fantastic-seven
```

```
fantastic-seven/
  .claude-plugin/  plugin.json, marketplace.json
  commands/        product.md, architect.md, build.md, change.md, dashboard.md, observability.md
  agents/          product-owner.md, architect.md, ai-engineer.md, backend-engineer.md,
                   ui-ux-engineer.md, qa-eval-engineer.md, devops-engineer.md
  skills/          product-checklist, adr-madr, agent-patterns, tool-design, evals,
                   agentic-ux, fastapi-conventions, terraform-recipes, deploy-recipes
  templates/       product.md, adr.md, architecture.md, plan.md, status.md, release-summary.md
  starter/         minimal tested app: FastAPI + LangGraph + React + Docker + CI
  hooks/           hooks.json, guard script, telemetry hooks
  scripts/         dashboard generator and observability setup (Python standard library only)
  observability/   local Grafana stack (docker compose) and its prebuilt dashboard
  examples/        one complete sample run
  docs/            design.md
  README.md, LICENSE (MIT), CONTRIBUTING.md, CHANGELOG.md
```

- **Agent files.** The versions of the Product Owner and Architect in `agents/` only answer questions during `/build`. Their discussions run through the commands.
- **Starter app.** Every project starts from a small, tested skeleton: `make up` streams one agent reply, and CI already runs gitleaks and the checks, with a manual-only deploy. There are no pre-built capability modules; the agents build those from the decision records, using the skills.
- **Customizing.** Change the defaults (stack, models, cloud) by editing the agent and skill files.
- **Versioning.** Semantic versions with a changelog. Pull requests run the same CI.

## Verification

FantasticSeven is considered working when:

- **The hook asks every time:** `git push`, `terraform apply`/`destroy` and a deploy command each trigger the confirmation.
- **The gates hold:**
  - `/architect` refuses to start before `product.md` is approved.
  - `/build` refuses to start before the architecture is approved.
  - No deploy is offered without a green QA report.
- **The discussions ask instead of assuming:**
  - The Product Owner asks about every checklist gap.
  - The Architect's traceability check catches gaps seeded on purpose.
- **A full run on a sample problem works:**
  - The app passes its must-have tests, `make eval` and the demo script.
  - QA sends at least one failure back, and that loop closes.
  - A `BLOCKED` question reaches the user, and the agent resumes after the answer.
- **Observability works:** after a sample run, `/dashboard` shows each agent's runs, cost by agent, the QA rounds and the current graph node, and the gates log lists each approved push.
- **Resume works:** a `/build` interrupted mid-story resumes at the saved node.
- **The starter works:** after a fresh clone, `make up` brings up a UI that streams an agent reply.

## References

- Anthropic: [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents), [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Product: [GitHub Spec Kit](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/), [BMAD PRD](https://docs.bmad-method.org/plan/write-a-prd/), [Levels of autonomy for AI agents](https://knightcolumbia.org/content/levels-of-autonomy-for-ai-agents-1)
- Architecture: [MADR](https://github.com/adr/madr), [AWS Well-Architected Agentic AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/conclusion.md)
- Agents: [LangGraph checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers), [AG-UI with LangGraph](https://docs.langchain.com/oss/python/deepagents/ag-ui), [CopilotKit](https://github.com/CopilotKit/CopilotKit)
- UX: [Smashing: UX patterns for agentic AI](https://smashingmagazine.com/2026/02/designing-agentic-ai-practical-ux-patterns/)
- Evals: [LangChain: agent eval readiness checklist](https://www.langchain.com/blog/agent-evaluation-readiness-checklist)
- DevOps: [OIDC for Terraform in GitHub Actions](https://oneuptime.com/blog/post/2026-02-23-how-to-use-oidc-authentication-for-terraform-in-github-actions/view)
