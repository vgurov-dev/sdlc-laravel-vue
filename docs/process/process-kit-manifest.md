# Process kit — greenfield transfer manifest

**Scenario:** empty repository → working process + green CI **before** application code.

---

## Transfer layers

### Layer 1 — Core (copy as-is)

| Path | Purpose |
| --- | --- |
| `docs/process/config.yaml` | stages, lanes (incl. `bootstrap`), optional_roles, audit_gates |
| `docs/process/pipeline.md`, `rules.md`, `glossary.md`, `docflow.md`, `audit-gates.md`, `README.md` | process SSOT (docflow v2 + 3 gates) |
| `docs/templates/module/**`, `docs/process/schemas/verdicts.schema.json`, `scripts/ci/validate-verdicts.py` + test | модуль/инкремент + вердикты гейтов |
| `docs/process/process-kit-manifest.md`, `project-profile-schema.md` | reusability docs |
| `docs/testops/` | TestOps templates (strategy, merge/isolation, smoke-spec template) |
| `.cursor/agents/*.md` | 13 agents: 7 authors + 3 gates + orchestrator + `visual-qa-reviewer`, `skill-factory` |
| `.cursor/skills/auditor-fail-closed/`, `git-branch-handoff-preflight/` | core skills |
| `.cursor/skills/{intake-bootstrap,requirements-discovery-pack,architecture-threat-boundaries,architecture-nfr-profile,implementation-contract-safety,change-integration,platform-security-baseline}/` | abstract policy skills (from the upstream framework) |
| `.cursor/skills/skill-factory/` | meta-skill for process kit evolution (on-demand) |
| `.cursor/skills/qa-workflow/` | bootstrap QA (BQA-*) |
| `scripts/ci/project-profile-lint.py` + test | profile schema gate |
| `scripts/ci/validate-process-kit.py` + test | Layer 1 completeness |
| `.cursor/hooks.json`, `.cursor/hooks/{sdlc_hooks.py,config.json}`, `.cursor/sandbox.json` | хуки оркестратора, guard'ы shell/secrets/prod, sandbox (см. `docs/kit/hooks-and-guards.md`) |
| `.cursor/scripts/{next-wave.py,pipeline_state.py}` + `scripts/ci/test_next_wave.py` | детерминированный расчёт следующей волны инкремента |
| `scripts/ci/pr-report-comment-bodies.sh`, `scripts/ci/parse-gate-verdicts.py`, `.github/workflows/pr-report-comments.yml` | секции отчёта в PR (вердикты гейтов из `verdicts.yaml`) |
| `.gitleaks.toml`, `.github/workflows/reusable-gitleaks.yml` | сканирование секретов |
| `scripts/ci/check-actions-pinned.py`, `scripts/ci/token-baseline.py`, `docs/kit/token-baseline.md`, `docs/process/token-budget.json` | pin actions по SHA; бюджет контекста |
| `scripts/ci/validate-data-spec.py` + test; `docs/process/data-spec.md`, `schemas/data-spec.schema.json`, `docs/templates/module/data-spec.yaml`; skill `data-spec-contract` | требование → данные → контракт → БД → копии → тесты |
| `scripts/ci/ui-static-lint.py` + test; `scripts/ci/ui-probes-selftest.sh` + fixtures; `templates/laravel-app/tests/ui-probes/`; skill `ui-probes` | детерминированные UI-пробы (токены, заголовки, переполнение, axe) |
| `scripts/ci/check-model-routing.py` + test; `docs/process/model-routing.{md,yaml}`; rule `model-routing.mdc` | уровень модели по ролям |
| `docs/kit/quality-gates.md`, `docs/kit/roadmap.md` | этап 2: гейты качества (PHPStan 2 + Larastan 3 L8, Deptrac, OpenAPI drift + oasdiff, coverage, Infection, OpenGrep, Trivy, N+1, size-limit, PHPBench); дорожная карта этапов 0–3 |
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

### Layer 3 — Instance (created by bootstrap increment)

| Artifact | Owner |
| --- | --- |
| `docker-compose*.yml`, `docker/` | infra-author |
| `.github/workflows/*` | infra-author (R5 patterns) |
| `scripts/server/`, `scripts/deploy/` | platform stands increment |
| `docs/platform/**`, `docs/testops/**` | follow-on increments |
| Vue Design System recipes + compiler skills (`docs/platform/design-system/recipes/`, `design-spec`, `ui-probes` route config) | **Layer 3** — instance Vue UI kit. Not Layer 1: greenfield may have no Vue UI. The kit ships the skills, **not** the design system itself. |

---

## First 5 PRs (new project)

### PR-1 — Process kit

- [ ] Layer 1 copied; `project-profile.yaml` from schema (minimal: `project`, `stack`, stub `compose.*`)
- [ ] CI: `gate-verdicts` + `project-profile-lint` only
- [ ] CI green

### PR-2 — Bootstrap increment: intake → architecture

- [ ] `docs/modules/platform/increments/001-bootstrap/pipeline/` — `lane: bootstrap`; `docs/modules/platform/spec.yaml`, `docs/arch/`
- [ ] Gates: intake, requirements, architecture → `approved`

### PR-3 — Local stack

- [ ] `docker-compose.yml` + `docker/`
- [ ] Profile: fill `compose.*`
- [ ] CI stack jobs with **guards** (R5 below)
- [ ] `code-gate` → `approved`

### PR-4 — App skeleton (if backend in scope)

- [ ] App in `stack.app_dir`, health at `qa.health_endpoint`
- [ ] PHP/frontend jobs activate via guards

### PR-5 — QA + runtime + release

- [ ] `qa-workflow` BQA-01…06
- [ ] All `ci.blocking_jobs` in profile green (incl. audit/phpstan when enabled)
- [ ] `acceptance-gate` after `code-gate` (hard_gate)
- [ ] `platform/001-bootstrap` → `done`

VPS stands → separate increment `platform/002-stands` (standard lane).

---

## R5 — CI bootstrap pattern

Guard — job stays green no-op until code exists:

`yaml
- id: detect
  run: echo "has_php=$([ -f src/composer.json ] && echo true || echo false)" >> "$GITHUB_OUTPUT"
- if: steps.detect.outputs.has_php == 'true'
  uses: shivammathur/setup-php@eb7c497e18156a6bbabfef1d3a82760b9eda3962 # 2.40.0
  # ...
- if: steps.detect.outputs.has_php != 'true'
  run: echo "No PHP app yet — skipping (bootstrap phase)"
`

**Gate rollout order** (each = small PR):

| Step | Jobs | When |
| --- | --- | --- |
| 1 | `gate-verdicts`, `project-profile-lint` | PR-1 |
| 2 | `php-quality`, `frontend-quality` (guarded) | PR-3 layout, PR-4 active |
| 3 | composer audit + phpstan inside php-quality | PR-5 |
| 4 | deploy / VPS | `platform-stands` |

**Anti-pattern:** all blocking gates in PR-1 with permanent red CI.

---

## Transfer done criteria

- [ ] 5 PR checklist complete; `platform/001-bootstrap` = `done`
- [ ] `docker compose up -d` → all `compose.required_up` Up
- [ ] All profile `ci.blocking_jobs` green
- [ ] First product increment can start in `standard` lane without waivers

## Docflow v2 (Layer 1)

| Path | Role |
|---|---|
| `scripts/ci/generate-module-docs.py`, `templates/laravel-app/app/Support/Attributes/{Implements,Covers}.php` | README модуля и матрица трассируемости из атрибутов |
| `scripts/ci/generate-release-notes.py` (+ тесты) | release notes из `delta.yaml` + `brief.md`, 0 LLM-токенов (CI job `gate-verdicts`, PR в `main`/`dev`) |
| `scripts/ci/check-migrations.py`, `docs/kit/migration-safety.md` | zero-token гейт миграций (CI job `migration-safety`) |
| `templates/laravel-app/deptrac.yaml`, `docs/kit/architecture-layers.md` | Deptrac 4.7: слои Laravel (шаг Deptrac в `reusable-php-quality.yml`, no-op без файла) |
| `templates/laravel-app/config/scramble.php`, `docs/kit/api-contracts.md` | Scramble 0.13 + oasdiff: дрейф `api/openapi.json` (php-quality) и breaking changes (CI job `api-contracts`), no-op без спеки |
| `templates/laravel-app/.ai/guidelines/sdlc-kit.md`, `docs/kit/laravel-boost.md`, `.cursor/mcp.json` | Laravel Boost 2.x: MCP, guidelines, skills |
| `templates/laravel-app/{tsconfig.typecheck.json,knip.json,rector.php,composer.scripts.json}` | vue-tsc / knip / rector в reusable quality workflows |
| `docs/process/model-routing.yaml` v2 | тиры reasoning/coding/fast/local, лейны, гейты |
| `docs/kit/` | внутренности кита: хуки и guard'ы, quality gates, архитектурные слои, API-контракты, Laravel Boost, migration safety, token baseline, roadmap |
