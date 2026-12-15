<div align="center">

# 🦸 FantasticSeven

### Seven AI agents that take your idea to a shipped agentic app.

**You bring the problem. They bring the product, the architecture, the code, the tests and the deploy.**<br/>
**You stay in charge of every decision.**

![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![LangGraph](https://img.shields.io/badge/LangGraph-agents-1C3C3C)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688)
![React](https://img.shields.io/badge/React-UI-61DAFB)
![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)
![Status](https://img.shields.io/badge/status-in%20development-orange)

</div>

---

## Why FantasticSeven?

AI coding tools are great at writing code, but a real agentic product needs more than code. It needs someone who understands the problem, someone who designs the system, engineers for every layer, a tester who won't sign off on broken work, and someone who ships it safely.

FantasticSeven gives you that whole team as a **Claude Code plugin**. Describe a business problem and the team turns it into a **full-stack agentic AI app**: a real agent core with tools, memory and human approval steps, a FastAPI backend, an elegant React UI, evals, CI/CD and cloud infrastructure.

- 🧭 **Spec-driven, not vibe-driven.** Every build starts from an approved product spec and written architecture decisions.
- 🙋 **Asks, never assumes.** If something isn't written down, the agents ask you.
- 🛡️ **You hold the keys.** Pushes, infrastructure changes, deploys and secrets always wait for your "go". A hook enforces this, so it doesn't depend on what an agent's prompt says.
- 🧪 **Evals before launch.** Golden examples, pass^3 consistency checks and safety tests are all decided up front.
- 🌍 **Any domain, any greenfield project.** Fintech, healthcare, retail, or your weekend side project.

## Meet the seven

| | Agent | Superpower |
|---|---|---|
| 🎯 | **Product Owner** | The single source of truth for the business. Turns a vague idea into stories, autonomy levels, failure modes and golden examples |
| 🏛️ | **Architect** | Works through every technical decision with you: options, trade-offs, a recommendation and a written decision record |
| 🤖 | **AI Engineer** | Builds the agent core: LangGraph graphs, tools, MCP, memory, RAG, guardrails, human-approval steps |
| ⚙️ | **Backend Engineer** | FastAPI, streaming, data layer, integrations, realistic demo data |
| 🎨 | **UI/UX Engineer** | Senior designer and frontend developer in one; makes every screen elegant and every agent action visible and controllable |
| 🔍 | **QA & Eval Engineer** | Independent checker: evals, safety tests, failure drills; sends work back until it passes |
| 🚀 | **DevOps Engineer** | Docker, Terraform, GitHub Actions with gitleaks, and a deploy that happens only after QA signs off and you say go |

## How it works

```mermaid
flowchart LR
  U((You)) <--> PO["🎯 /product"]
  PO -->|spec approved| AR["🏛️ /architect"]
  U <--> AR
  AR -->|blueprint approved| B["/build"]
  B --> P["🤖 ⚙️ 🎨<br/>build in parallel"]
  P --> QA["🔍 QA & Evals"]
  QA -->|fix loop| P
  QA -->|green| R["Release summary"]
  R -->|your go| D["🚀 Deploy"]
```

```text
/product "Help small clinics triage patient messages"   # discover the product together
/architect                                              # decide the tech, one area at a time
/build                                                  # the team builds, tests and prepares the release
/change "Add SMS notifications"                         # change course mid-build; only affected work reruns
```

## What you get

```
factory/
  product.md        the product spec: the single source of truth
  adr/              one decision record per technical choice (MADR)
  architecture.md   C4 diagrams, agent graph, API contract
  plan.md           small, testable tasks with owners
  qa-report.md      eval scores, pass^3, latency and cost
agents/             LangGraph agent core: graphs, prompts, tools, memory, RAG
backend/            FastAPI API, streaming, data layer
frontend/           React + TypeScript, streaming UI with approval cards
infra/              Terraform modules for your chosen cloud
.github/workflows/  CI with gitleaks, plus manual-only deploys
```

**Default stack:** Python, FastAPI, LangChain, LangGraph, Claude (Opus 5.5), React, Vite, TypeScript, CopilotKit, Docker, Terraform and GitHub Actions. The Architect can change any part of it with you, and records the reason.

## Install

> 🚧 FantasticSeven is in active development. The commands below are where it's heading.

```text
/plugin marketplace add krishna-mohan24/fantastic-seven
/plugin install fantastic-seven
```

## You're always in control

| Action | What happens |
|---|---|
| `git push` | Asks you first |
| `terraform apply` / `destroy` | Asks you first |
| Cloud deploy | Only after QA is green, then your go on the release summary |
| Migrations on a deployed database | Asks you first |
| Cloud secrets | Asks you first |
| Failed smoke test after a deploy | Reports why it failed and asks whether to roll back or fix forward |

## Learn more

- 📐 [Full design](docs/design.md): every agent, gate and file, in detail

## Contributing

Ideas, issues and pull requests are welcome. Contribution guidelines will come with the first release.

## License

MIT

<div align="center">

**Built with Claude Code. Assembled by seven agents. Shipped by you.**

</div>
