# Plan: <name>

Small, testable tasks. `/build` routes each task by its owner: `ai`, `backend`, `ui`, `qa`, `devops`.
A task is ready when all its dependencies are done. Ready tasks with different owners run in parallel.

| ID | Story | Owner | Task | Acceptance test | Depends on | Parallel |
|---|---|---|---|---|---|---|
| t01 | — | devops | Local environment: `make up` starts every service | `make up` then `curl /health` returns 200 | — | no |
| t02 | — | backend | Mock-mode API that streams canned events | stream test passes in mock mode | t01 | yes |
| t03 | s01 | ai | <task> | <test> | t01 | yes |

## Stories in build order
1. s01: <title>
