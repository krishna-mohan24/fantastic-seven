---
name: git-conventions
description: FantasticSeven git conventions - branch names, commit and PR titles with type emojis, one branch per story, layer-ordered commits, small PRs and the PR template. Use when naming a branch, writing a commit or PR, or reviewing names.
---

# Git conventions

## Branches: `<type>/<scope>-<short-description>`
Lowercase, hyphens, at most 50 characters, no emojis. Scope: `agents`, `backend`, `frontend`, `infra`, or a story ID
like `s03`. Examples: `feat/s03-triage-inbox`, `fix/backend-stream-timeout`, `infra/cloudrun-terraform`.

## Commits and PR titles: `<emoji> <type>(<scope>): <summary>`
| Emoji | Type | Use for |
|---|---|---|
| ✨ | feat | a new capability |
| 🐛 | fix | a bug fix |
| ✅ | test | tests and evals only |
| 🏗️ | infra | Terraform, Docker, cloud |
| 👷 | ci | pipelines |
| 📝 | docs | documentation |
| ♻️ | refactor | no change in behavior |
| 🔧 | chore | dependencies and configuration |

Imperative mood ("add", not "added"), no trailing period. Example: `✨ feat(agents): add supervisor graph with approval interrupt`.

## Strategy
1. One branch per story, thin and end to end.
2. Commits in layer order: agents, backend, frontend, tests.
3. About 400 changed lines per PR at most (lock files and generated code excluded); split the story if bigger.
4. Open the PR only after QA is green, with the PR template filled in (what and why, serves, review guide, evidence,
   checklist).
5. Non-story work gets its own small branch: `ci/gitleaks`, `chore/backend-deps`.
6. PRs are squash-merged; `main` is protected; branches are deleted after merge.

Check a name: `^(feat|fix|test|infra|ci|docs|refactor|chore)/[a-z0-9]+(-[a-z0-9]+)*$`, 50 characters at most.
