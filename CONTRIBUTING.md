# Contributing to FantasticSeven

Thanks for helping! A few rules keep the history clean and reviews fast.

## Branches
`<type>/<scope>-<short-description>`: lowercase, hyphens, at most 50 characters, no emojis.
Examples: `feat/plugin-dashboard`, `fix/plugin-guard-push`, `docs/factory-readme`.

## Commits and PR titles
`<emoji> <type>(<scope>): <summary>`, imperative mood, no trailing period.

| Emoji | Type | Use for |
|---|---|---|
| ✨ | feat | a new capability |
| 🐛 | fix | a bug fix |
| ✅ | test | tests and evals only |
| 🏗️ | infra | Terraform, Docker, cloud |
| 👷 | ci | pipelines |
| 📝 | docs | documentation |
| ♻️ | refactor | no change in behavior |
| 🔧 | chore | dependencies, configuration |

Example: `✨ feat(plugin): add live dashboard`.

## Pull requests
- Keep them small (about 400 changed lines at most).
- Fill in the PR template: what and why, review guide, evidence, checklist.
- CI must be green: naming check, gitleaks, hook tests, plugin validation.
- PRs are squash-merged.

## Local checks
```bash
python3 -m unittest discover -s tests   # hook and dashboard tests
claude plugin validate .                 # manifests, agents, commands, skills
gitleaks detect --no-banner              # secrets
```

See [docs/design.md](docs/design.md) for how the factory works.
