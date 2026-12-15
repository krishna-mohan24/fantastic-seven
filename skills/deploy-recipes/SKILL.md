---
name: deploy-recipes
description: Release and deploy procedure for FantasticSeven apps - release summary, manual GitHub Actions deploys behind a protected environment, smoke tests, rollback, and the Render/Railway fallback. Use when preparing or running a release.
---

# Deploy recipes

## The release, in order
1. QA is green (`factory/qa-report.md` verdict PASS). Otherwise don't offer a deploy.
2. Build and tag images with the commit SHA; push only after the user's go (the guard hook asks).
3. Write `factory/release-summary.md` and stop. The user reads it and says go, or not.
4. Deploy through the `deploy` workflow (`workflow_dispatch`, protected environment, the user as required reviewer),
   or locally with the same commands; each apply, push and deploy is gated by the guard hook.
5. Smoke test: `GET /health` returns 200, then one golden path end to end.
6. On failure: report the failing check, a log excerpt and the likely cause, with both options (roll back to the
   previous tag, or fix forward). Never roll back on your own.

## Rollback
Redeploy the previous image tag (Cloud Run: shift traffic to the previous revision; Container Apps: activate the
previous revision; App Runner/ECS: redeploy the previous task definition). Database migrations roll back only if the
summary said they can.

## Fallback: Render or Railway
If the chosen cloud keeps failing, offer this instead, and only with the user's go:
- Render: a `render.yaml` blueprint with a web service per Dockerfile and a managed Postgres; secrets in the dashboard.
- Railway: `railway up` per service, a Postgres plugin, variables set in the project.
Both deploy from the same Dockerfiles, so nothing in the app changes.
