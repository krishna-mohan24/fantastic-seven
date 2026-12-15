# Templates

`/product`, `/architect` and `/build` copy these into a project's `factory/` folder.

| Template | Copied to | Written by |
|---|---|---|
| `product.md` | `factory/product.md` | Product Owner, with the user |
| `adr.md` | `factory/adr/NNN-<title>.md` | Architect, one per decision |
| `architecture.md` | `factory/architecture.md` | Architect |
| `plan.md` | `factory/plan.md` | Architect |
| `status.md` | `factory/status.md` | `/build` only |
| `state.json` | `factory/state.json` | `/build` only |
| `qa-report.md` | `factory/qa-report.md` | QA & Eval Engineer |
| `handoff.md` | `factory/handoff/<agent>.md` | each builder |
| `release-summary.md` | `factory/release-summary.md` | DevOps Engineer |
| `pull_request.md` | `.github/pull_request_template.md` | DevOps Engineer, at setup |

## `state.json`: the build checkpoint

`/build` rewrites it after every step and `/build resume` re-enters at `node`. The telemetry hook turns each change into
events for `/dashboard`, so keep to these names.

```jsonc
{
  "version": 1,
  "node": "build",                  // the current step, one of the node IDs below
  "story": "s01",                   // the story being built, or null
  "started_at": "2026-01-05T10:00:00Z",
  "updated_at": "2026-01-05T10:42:00Z",
  "stories": {
    "s01": {"title": "Triage inbox", "state": "qa", "qa_rounds": 1, "branch": "feat/s01-triage-inbox", "pr": null}
  },
  "tasks": {
    "t03": {"story": "s01", "owner": "ai", "state": "done", "agent_id": "a1b2", "blocker": null}
  },
  "questions": [
    {"id": "q1", "task": "t03", "agent": "ai-engineer", "kind": "product", "text": "Which currency?",
     "asked_at": "2026-01-05T10:20:00Z", "answered_by": "product-owner", "answer": "EUR, per BR3",
     "answered_at": "2026-01-05T10:21:00Z"}
  ],
  "evals": {"pass3": 0.9, "threshold": 0.85, "constraint_violations": 0}
}
```

**Node IDs:** `gate`, `setup`, `pick`, `build`, `answer` (Product Owner or Architect answers a question), `ask` (ask the
user), `qa`, `fix`, `pr`, `integrate`, `accept`, `release`, `deploy`, `smoke_ask` (smoke test failed: ask the user),
`docs`, `done`.

**Story states:** `todo`, `building`, `qa`, `fix`, `pr_ready`, `accepted`, `rejected`.
**Task states:** `todo`, `running`, `done`, `blocked`, `failed`.
**Question kinds:** `product`, `tech`. `answered_by` is `product-owner`, `architect` or `user`; empty while open.
