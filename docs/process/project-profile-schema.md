# `project-profile.yaml` — schema (v0)

**Part of:** [process-kit-manifest.md](./process-kit-manifest.md).  
**Instance file:** `project-profile.yaml` (repo root; kit ships [`project-profile.example.yaml`](../../project-profile.example.yaml)).  
**Validator:** `scripts/ci/project-profile-lint.py` + CI job `project-profile-lint`.

Skills describe **patterns**; the profile holds **instance values**. New project = copy kit + fill one file.

---

## Schema

`yaml
# --- identity ---
project: <slug>                  # kebab-case
description: <one line>

# --- stack ---
stack:
  backend: laravel | none
  frontend: vue-inertia | none
  app_dir: src
  php_version: "8.4"
  node_version: "22"

# --- local compose ---
compose:
  file: docker-compose.yml
  overrides:
    test: docker-compose.test.yml
    staging: docker-compose.staging.yml
  app_service: app
  app_container: app              # from profile — do not hardcode in SKILL.md
  node_service: node
  node_container: node
  http_service: nginx
  db_service: db
  required_up: [app, nginx, db, node]
  internal_only: [search]         # optional — services that never publish host ports
  one_shot_ok_exited: [composer]  # optional — may show Exited

# --- remote stands (optional) ---
remote:
  model: single-ip | per-env | none
  ssh_port: 2211
  deploy_user: deploy
  app_path: /home/deploy/apps/<repo>
  profiles: [test, staging]
  health_url:
    test: "http://<ip>/up"
    staging: "https://<ip>/up"

# --- CI ---
ci:
  workflows_dir: .github/workflows
  primary_workflow: ci.yml
  blocking_jobs:                  # job ids in primary_workflow
    - actionlint
    - php-quality
    - frontend-quality
    - gate-verdicts
  advisory_jobs: [pr-report-comments]

# --- QA ---
qa:
  testops: none | reportportal
  smoke_dir: tests/smoke
  health_endpoint: /up
`

---

## QA thresholds (`qa.thresholds`)

Явные пороги UI-качества — источник истины для стенда: `tests/ui-probes` (axe-core) падает на нарушениях с impact из `fail_on_impact` сверх `max_violations`; `lighthouserc.json` (`templates/laravel-app/`) держит те же значения (`categories:*` minScore, `largest-contentful-paint`, `cumulative-layout-shift`, `total-blocking-time`). `acceptance-gate` и `visual-qa-reviewer` сверяют evidence с этими порогами, а не со «своими» значениями. Менять пороги — через `infra-author` и согласие PO.

## Skill rules

1. Read profile first step. Missing file → fail closed (copy template from kit).
2. No instance constants in `SKILL.md` (container names, ports such as the SSH port, …) — cite profile keys.
3. `stack.backend: none` → laravel skills n/a; `remote.model: none` → vps skills n/a.
4. Profile changes via **infrastructure stage** (platform contract).

---

## Validation (CI)

`project-profile-lint` checks:

- Required keys and enums
- `compose.required_up` ⊆ services in `compose.file`
- `ci.blocking_jobs` ⊆ job ids in `ci.primary_workflow`
- Override files exist when listed

Skills additionally validate semantics for their zone (lazy, fail-closed).

---

## Skill migration backlog

| Skill | Profile keys | Migration |
| --- | --- | --- |
| `docker-compose-runtime-preflight` | `compose.*` | **done** |
| `vps-ci-cd-delivery` | `remote.*`, `compose.overrides.*` | **done** |
| `vps-deploy-integration-gate` | `remote.*`, `compose.*`, `qa.health_endpoint` | **done** |
| `application-security-gate` | `ci.blocking_jobs`, `stack.*` | **done** |
| `ci-workflow-delivery` | `ci.*` | **done** |
| `qa-workflow`, `qa-automated-tests`, `frontend-docker-integration-gate`, `manual-e2e-stack-tester` | `compose.*`, `qa.*` | **done** |
| `infrastructure-compose-delivery` | `compose.*` | partial (network name) |

Behavior unchanged until each skill is migrated — profile holds current values as-is.
