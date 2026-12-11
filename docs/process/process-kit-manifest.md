# Process kit — greenfield transfer manifest

**Part of:** [process-reusability.md](./process-reusability.md) → R4, R5.  
**Scenario:** empty repository → working process + green CI **before** application code.

---

## Transfer layers

### Layer 1 — Core (copy as-is)

| Path | Purpose |
| --- | --- |
| `docs/process/config.yaml` | lanes (incl. `bootstrap`), domains, hard_gates (incl. artifact close-gates), artifact_gates.effective_at (kit default = epoch: gates apply from day one) |
| `docs/process/pipeline.md`, `rules.md`, `glossary.md`, `context-map.md`, `handoff-to-dev.md`, `traceability.md` | process SSOT |
| `docs/process/process-reusability.md`, `process-kit-manifest.md`, `project-profile-schema.md` | reusability docs |
| `docs/process/templates/` | audit-notes, handoff, report |
| `docs/process/principles.md`, `docflow.md`, `handoff-checklist.md`, `onboarding.md` | principles, document flow, handoff checklist, onboarding (from the upstream framework) |
| `docs/process/epic-model.md`, `final-audit-and-process-feedback.md`, `schemas/`, extra `templates/*` | **optional** modules (epic recognition, final audit / risks / process feedback) — copy if you adopt them |
| `docs/testops/` | TestOps templates (strategy, merge/isolation, smoke-spec template) |
| `docs/process/infrastructure-triad.md` | infrastructure domain |
| `.cursor/agents/*.md` | triad agents + orchestrator + optional (`skill-factory`, `visual-qa-reviewer`) |
| `.cursor/skills/auditor-fail-closed/`, `triad-agent-governance/`, `planner-scope-guardrails/`, `git-branch-handoff-preflight/` | core skills |
| `.cursor/skills/{epic-recognition,intake-bootstrap,requirements-discovery-pack,architecture-threat-boundaries,architecture-nfr-profile,implementation-contract-safety,change-integration,platform-security-baseline}/` | abstract policy skills (from the upstream framework) |
| `.cursor/skills/skill-factory/` | meta-skill for process kit evolution (on-demand) |
| `.cursor/skills/qa-workflow/` | bootstrap QA (BQA-*) |
| `scripts/ci/validate-pipeline-auditors.py` + test | process CI gate |
| `scripts/ci/project-profile-lint.py` + test | profile schema gate |
| `scripts/ci/validate-process-kit.py` + test | Layer 1 completeness |
| `scripts/ci/validate-audit-reports.py` + test | гейт против пустых/формальных аудитов |
| `.cursor/hooks.json`, `.cursor/hooks/{sdlc_hooks.py,config.json}`, `.cursor/sandbox.json` | хуки оркестратора, guard'ы shell/secrets/prod, sandbox (см. `hooks-and-guards.md`) |
| `.cursor/scripts/next-wave.py` + `scripts/ci/test_next_wave.py` | детерминированный расчёт следующей волны |
| `.gitleaks.toml`, `.github/workflows/reusable-gitleaks.yml` | сканирование секретов |
| `scripts/ci/check-actions-pinned.py`, `scripts/ci/token-baseline.py`, `docs/process/token-{baseline.md,budget.json}` | pin actions по SHA; бюджет контекста |
| `scripts/ci/validate-requirements-coverage.py`, `validate-acceptance.py`, `src-inventory.py` + `test_requirements_acceptance.py`; `docs/process/acceptance.md`; skill `acceptance-verification` | полнота требований и приёмка (fail-closed) |
| `scripts/ci/validate-data-spec.py` + test; `docs/process/data-spec.md`, `schemas/data-spec.schema.json`, `docs/templates/data-spec.yaml`; skill `data-spec-contract` | требование → данные → контракт → БД → копии → тесты |
| `scripts/ci/ui-static-lint.py` + test; `scripts/ci/ui-probes-selftest.sh` + fixtures; `templates/laravel-app/tests/ui-probes/`; skill `ui-probes` | детерминированные UI-пробы (токены, заголовки, переполнение, axe) |
| `scripts/ci/check-model-routing.py` + test; `docs/process/model-routing.{md,yaml}`; rule `model-routing.mdc` | уровень модели по ролям |
| `docs/process/quality-gates.md`, `docs/process/roadmap.md` | этап 2: гейты качества (Larastan L8, coverage, Infection, OpenGrep, Trivy, N+1, size-limit, PHPBench); дорожная карта этапов 0–3 |
| `scripts/ci/check-coverage.py` + test; `.github/workflows/{reusable-infection,reusable-size-limit,reusable-phpbench,nightly-quality}.yml`; `security.yml` jobs `opengrep`, `trivy` | гейты этапа 2 (no-op без конфигов в `src/`) |
| `templates/laravel-app/{phpstan.neon,infection.json5,phpbench.json,.size-limit.json}`, `tests/Concerns/AssertsQueryCount.php`, `tests/Feature/Perf/`, `tests/Benchmark/`, `database/seeders/StressFixturesSeeder.php` | шаблоны приложения под гейты этапа 2 |
| `scripts/dev/playwright-mcp.sh` | запуск Playwright MCP на `127.0.0.1:8931` (`.cursor/mcp.json`) |
| `infra/ansible/` (roles `docker-compose`, `github-runner`, `ephemeral-stand`; playbooks bootstrap/setup-runner/deploy/destroy/rollback; Molecule `default`), `.yamllint.yml`, `.github/workflows/infra-ci.yml` | этап 3: dev-сервер и эфемерные стенды `stand-<id>` (только dev, никогда прод) |
| `.github/workflows/{stand-checks,reusable-stand-lifecycle,stand-ttl-cleanup,reusable-k6,reusable-lighthouse,reusable-playwright-stand,reusable-zap}.yml`; `templates/laravel-app/{lighthouserc.json,tests/perf/k6/}` | этап 3: проверки против `STAND_URL` на раннере `[self-hosted, stand]` |
| `docs/infra/{self-hosted-runner,rollback-drill,terraform-rf-guide}.md`, `scripts/ops/rollback-drill.sh`, `infra/terraform/` (скелет) | эксплуатация стендов, учения по откату, Terraform через зеркала РФ (этап 4) |
| `docs/templates/arch/` | скелет `docs/arch/` продукта (vision, ADR, NFR, threat boundaries, data dictionary) |
| `project-profile.yaml` (kit ships `project-profile.example.yaml` — copy and fill) | instance profile (Layer 2 template source) |

### Layer 2 — Parameterized (copy + fill `project-profile.yaml`)

| Path | Profile keys |
| --- | --- |
| `docker-compose-runtime-preflight` | `compose.*` |
| `infrastructure-compose-delivery` | `compose.*`, `stack.*` |
| `ci-workflow-delivery` | `ci.*` |
| `application-security-gate` | `ci.blocking_jobs`, `stack.*` |
| `backend-*`, `frontend-*`, `qa-*` | `stack.*`, `qa.*` |
| `vps-ci-cd-delivery`, `vps-deploy-integration-gate` | `remote.*` (skip vps skills if `remote.model: none`) |
| `AGENTS.md` (kit ships `AGENTS.example.md` — merge with the Laravel Boost output) | service names from profile |

### Layer 3 — Instance (created by bootstrap epic)

| Artifact | Owner |
| --- | --- |
| `docker-compose*.yml`, `docker/` | infrastructure-generator |
| `.github/workflows/*` | infrastructure-generator (R5 patterns) |
| `scripts/server/`, `scripts/deploy/` | platform-stands epic |
| `docs/platform/**`, `docs/testops/**` | follow-on epics |
| Vue Design System recipes + compiler skills (`docs/platform/design-system/recipes/`, `design-spec`, `ui-probes` route config) | **Layer 3** — instance Vue UI kit. Not Layer 1: greenfield may have no Vue UI. The kit ships the skills, **not** the design system itself. |

---

## First 5 PRs (new project)

### PR-1 — Process kit

- [ ] Layer 1 copied; `project-profile.yaml` from schema (minimal: `project`, `stack`, stub `compose.*`)
- [ ] CI: `pipeline-auditors` + `project-profile-lint` only
- [ ] `docs/epic/INDEX.md`: `platform-bootstrap | planned`
- [ ] CI green

### PR-2 — Bootstrap epic: intake → architecture

- [ ] `docs/epic/platform-bootstrap/` — `lane: bootstrap`, REQUIREMENTS, architecture.md
- [ ] Auditors: intake, requirements, architecture → `approved`

### PR-3 — Local stack

- [ ] `docker-compose.yml` + `docker/`
- [ ] Profile: fill `compose.*`
- [ ] CI stack jobs with **guards** (R5 below)
- [ ] `infrastructure-auditor` → `approved`

### PR-4 — App skeleton (if backend in scope)

- [ ] App in `stack.app_dir`, health at `qa.health_endpoint`
- [ ] PHP/frontend jobs activate via guards

### PR-5 — QA + runtime + release

- [ ] `qa-workflow` BQA-01…06
- [ ] All `ci.blocking_jobs` in profile green (incl. audit/phpstan when enabled)
- [ ] `runtime-auditor` after `infrastructure-auditor` (hard_gate)
- [ ] `platform-bootstrap` → `done`

VPS stands → separate epic `platform-stands` (standard lane).

---

## R5 — CI bootstrap pattern

Guard — job stays green no-op until code exists:

```yaml
- id: detect
  run: echo "has_php=$([ -f src/composer.json ] && echo true || echo false)" >> "$GITHUB_OUTPUT"
- if: steps.detect.outputs.has_php == 'true'
  uses: shivammathur/setup-php@eb7c497e18156a6bbabfef1d3a82760b9eda3962 # 2.40.0
  # ...
- if: steps.detect.outputs.has_php != 'true'
  run: echo "No PHP app yet — skipping (bootstrap phase)"
```

**Gate rollout order** (each = small PR):

| Step | Jobs | When |
| --- | --- | --- |
| 1 | `pipeline-auditors`, `project-profile-lint` | PR-1 |
| 2 | `php-quality`, `frontend-quality` (guarded) | PR-3 layout, PR-4 active |
| 3 | composer audit + phpstan inside php-quality | PR-5 |
| 4 | deploy / VPS | `platform-stands` |

**Anti-pattern:** all blocking gates in PR-1 with permanent red CI.

---

## Transfer done criteria

- [ ] 5 PR checklist complete; `platform-bootstrap` = `done`
- [ ] `docker compose up -d` → all `compose.required_up` Up
- [ ] All profile `ci.blocking_jobs` green
- [ ] First product epic can start in `standard` lane without waivers

## Docflow v2 cleanup (Layer 1 additions)

| Path | Role |
|---|---|
| `docs/process/docflow-v2.md`, `docs/templates/module/**` | модуль = источник правды, инкремент = brief + delta + verdicts |
| `docs/process/audit-gates.md`, `docs/process/schemas/verdicts.schema.json`, `scripts/ci/validate-verdicts.py` | 3 LLM-гейта + детерминированный release |
| `scripts/ci/generate-module-docs.py`, `templates/laravel-app/app/Support/Attributes/{Implements,Covers}.php` | README модуля и матрица трассируемости из атрибутов |
| `scripts/ci/check-migrations.py`, `docs/process/migration-safety.md` | zero-token гейт миграций (CI job `migration-safety`) |
| `templates/laravel-app/{tsconfig.typecheck.json,knip.json,rector.php,composer.scripts.json}` | vue-tsc / knip / rector в reusable quality workflows |
| `docs/process/model-routing.yaml` v2 | тиры reasoning/coding/fast/local, лейны, гейты |
