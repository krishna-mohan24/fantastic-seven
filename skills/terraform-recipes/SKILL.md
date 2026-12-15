---
name: terraform-recipes
description: Terraform layout and recipes for deploying a FantasticSeven app - remote state, modules per cloud (Cloud Run, Azure Container Apps, AWS App Runner/ECS), secrets, OIDC from GitHub Actions, budgets and teardown. Use when writing infra/.
---

# Terraform recipes

## Layout
```
infra/terraform/
  main.tf  variables.tf  outputs.tf  versions.tf   # providers pinned
  envs/<env>.tfvars                                 # no secrets in tfvars
  modules/{app,database,secrets,storage,dns}/
```
- **Remote state with locking:** GCS bucket, Azure Storage, or S3 with native lock file. Created once, by hand or a
  bootstrap folder, documented in the handoff.
- **Plan in CI, apply only by hand:** PRs run `terraform plan -out=plan.out` and post the summary. Apply runs from a
  `workflow_dispatch` job behind a protected environment, using the saved plan.
- **OIDC:** GitHub Actions federates to the cloud (Workload Identity Federation / Azure federated credential / AWS IAM
  OIDC role). No keys in GitHub secrets.

## Per cloud (smallest settings)
| Cloud | Compute | Database | Secrets |
|---|---|---|---|
| Google Cloud | Cloud Run, min instances 0 | Cloud SQL Postgres, smallest tier | Secret Manager, mounted as env |
| Azure | Container Apps, scale to 0 | Postgres Flexible Server, burstable | Key Vault references |
| AWS | App Runner (or ECS Fargate) | RDS Postgres, t4g.micro | Secrets Manager |

Secrets: Terraform creates the secret *containers* only; values are set by the user, never in state or code.

## Must-haves
- `terraform fmt -check`, `validate`, and `plan` clean in CI.
- A budget alert at the user's monthly limit.
- `make destroy` runs `terraform destroy` (the guard hook asks the user first).
