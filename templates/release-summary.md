# Release summary: <version or date>

> Nothing is deployed until the user reads this and gives an explicit go.

**Environment:** <staging | production> · **Prepared by:** devops-engineer · **QA:** <green, link to qa-report.md>

## What changed
| Story | PR | Commits |
|---|---|---|

## Images
| Service | Tag | Digest |
|---|---|---|

## Infrastructure plan
```
<terraform plan summary: N to add, N to change, N to destroy>
```
<Call out anything destroyed or replaced.>

## Database migrations
<none, or each migration and whether it can be rolled back>

## Secrets
<none changed, or which secret names are created or changed (never values)>

## Cost impact
<monthly estimate before and after>

## Rollback
<the exact command or workflow to roll back>

## Smoke test after deploy
- `/health` returns 200
- golden path: <one journey>
