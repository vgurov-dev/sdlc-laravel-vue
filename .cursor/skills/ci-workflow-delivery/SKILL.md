---
name: ci-workflow-delivery
description: Delivers and audits GitHub Actions workflows for the project CI. Use when editing .github/workflows/, adding blocking jobs, workflow secrets references, concurrency, or CI validators under scripts/ci/. Deploy to VPS is server-side only (scripts/deploy/deploy.sh).
---

# CI Workflow Delivery

## Profile (read first)

Read **`project-profile.yaml`**: `ci.workflows_dir`, `ci.primary_workflow`, `ci.blocking_jobs`, `ci.advisory_jobs`, `stack.php_version`, `stack.app_dir`. New blocking jobs must be added to profile **and** workflow.

## When to use

Triggers: `.github/workflows/ci.yml`, `pr-report-comments.yml`, new workflow files, `scripts/ci/*.py` validators.

**Pair with:** `application-security-gate` (SEC-05 supply chain, blocking audit jobs).
**VPS deploy:** not in GHA — `scripts/deploy/deploy.sh` on server; after deploy use `vps-deploy-integration-gate`. Job `deploy-scripts` runs `preflight-local-deploy.sh` as **local** proof of deploy-script changes (not a remote deploy).

## Source of truth

| File | Role |
| --- | --- |
| `.github/workflows/ci.yml` | PR/push `dev`/`main`: actionlint, reusable PHP/frontend quality, pipeline-auditors |
| `.github/workflows/reusable-php-quality.yml` | Pint, PHPStan, PHPUnit, composer audit (one composer install) |
| `.github/workflows/reusable-frontend-quality.yml` | ESLint + Vite build |
| `.pre-commit-config.yaml` | Local: Pint, PHPStan, ESLint, actionlint (`scripts/pre-commit/`) |
| `scripts/deploy/deploy.sh` | Test/staging deploy on VPS (manual SSH session) |
| `docs/process/pipeline.md` § PR to dev | auditor matrix CI |

## Applicability formula

- **When:** CI behavior changes or new gate added.
- **Must:** job fails closed for security/supply-chain gates; reproducible from PR.
- **Must not:** `continue-on-error: true` on blocking security jobs without waiver in epic.
- **Done:** workflow syntax valid, self-tests for validators pass, PR shows green on touched jobs.

## Workflow design rules

| Topic | Rule |
| --- | --- |
| **Working directory** | Laravel app in `./src` — `defaults.run.working-directory: src` for PHP/npm jobs |
| **PHP** | `shivammathur/setup-php@v2`, 8.4, extensions match app needs |
| **Concurrency** | `ci-${{ github.workflow }}-${{ github.ref }}`, cancel in-progress |
| **Permissions** | `contents: read` default; elevate only when needed |
| **Blocking vs advisory** | Jobs listed in **`ci.blocking_jobs`** = blocking; **`ci.advisory_jobs`** = advisory |
| **PR-only jobs** | `if: github.event_name == 'pull_request'` for epic auditor validation |
| **Secrets in `if`** | **Forbidden** — map to job `env` or use `vars` |
| **Reusable workflows** | Prefer `reusable-php-quality` / `reusable-frontend-quality` — avoid duplicate composer installs |

## Adding a new CI job

1. Add job to `ci.yml` (or dedicated workflow with clear name).
2. If validator script — add `scripts/ci/test_*.py` self-test.
3. Update `docs/process/pipeline.md` CI bullet if epic gates change.
4. Run self-test locally if Python available; otherwise rely on CI job `pipeline-auditors`.
5. Document in infrastructure plan: job name, blocking?, paths filter?.

## Local quality gates

- **pre-commit:** `pip install pre-commit && pre-commit install` from repo root.
- Hooks call `scripts/pre-commit/*` — Docker when `app`/`node` Up, else `src/` on host.
- Align with CI: `composer pint:test`, `composer phpstan`, `npm run lint` in `src/`.

## VPS deploy (out of GHA scope)

- Test: `bash scripts/deploy/deploy.sh test dev` on VPS as `deploy` user.
- Staging: `bash scripts/deploy/deploy.sh staging main`.
- After deploy: `vps-deploy-integration-gate` (curl, compose ps, log tail).

## Implemented CI tooling

- `actionlint` job in `ci.yml`
- `paths-ignore` on `ci.yml` for docs-only changes
- Push to `dev` and `main` run the same quality jobs as PRs (without pipeline-auditors on push)

## Auditor evidence (INF-03, INF-04)

| Check | Command / source |
| --- | --- |
| Jobs green | GitHub Actions PR checks |
| No secrets in diff | `git diff` — no `password`, `private_key`, raw tokens |
| Validator self-test | `python3 scripts/ci/test_validate_pipeline_auditors.py` |

## Must not

- Disable failing security job to green CI without epic waiver
- Run `composer update` in CI without documenting lock drift strategy
- Add workflow that pushes to `main` without branch protection alignment
- Re-add SSH deploy workflows without explicit product decision (deploy is server-side)
