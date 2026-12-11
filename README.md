# sdlc-laravel-vue

Переиспользуемый **SDLC-кит для проектов на Laravel + Vue (Inertia)**: агенты, правила и навыки Cursor, процессные документы, шаблоны артефактов и GitHub Actions, которые вместе образуют управляемый конвейер «требования → архитектура → дизайн → контракты → backend/frontend → QA → runtime → релиз».

Кит выделен из рабочего проекта и обобщён: проектные названия, доменные термины, пути, URL и имена секретов заменены на нейтральные формулировки или помечены плейсхолдерами (`<project-name>`, `<app-container>`, `<integration-branch>`, `<search-service>` и т.п.). Секретов и токенов в ките нет.

---

## Что внутри

```
.cursor/
  agents/        39 агентов: триады planner / generator / auditor по доменам (вкл. acceptance) + pipeline-orchestrator
                 + on-demand (skill-factory, visual-qa-reviewer)
  rules/         11 правил Cursor (.mdc): docker compose, deploy-local-first, shell-scripts-durable, ...
  skills/        57 навыков (SKILL.md): Laravel/Vue delivery, QA, security, design/UI probes, acceptance, data spec, infra, CI
  scripts/       ensure-docker.sh, install.sh, start.sh, prepare-env.sh  (окружение Cursor / Cloud Agent)
                 next-wave.py  (детерминированный расчёт следующей волны конвейера)
  hooks.json     хуки Cursor (работают и в cloud agents): якорь роли, guard'ы, stop-check
  hooks/         sdlc_hooks.py + config.json (режимы, секреты, prod-хосты, якоря)
  sandbox.json   sandbox терминала: workspace_readwrite, сеть deny + allowlist реестров
  mcp.json       MCP: Laravel Boost + Playwright (без секретов)
  environment.json   конфигурация окружения Cursor (порты app 8080, vite 5173)
.github/workflows/
  ci.yml                       пример вызывающего workflow для Laravel backend + Vue frontend
  reusable-php-quality.yml     workflow_call: Pint, PHPStan, PHPUnit, composer audit
  reusable-frontend-quality.yml  workflow_call: ESLint, Vite build, (опц.) тесты
  pr-report-comments.yml       комментарии к PR по секциям отчёта закрытия
  security.yml / reusable-gitleaks.yml   сканирование секретов gitleaks (.gitleaks.toml)
  dependabot.yml (в .github/)  обновление закреплённых по SHA actions
docs/
  process/       SSOT процесса: config.yaml (lanes, hard gates), pipeline.md, rules.md, glossary.md,
                 context-map.md, traceability.md, handoff-to-dev.md, infrastructure-triad.md,
                 admin-panel-screens.md, process-kit-manifest.md, project-profile-schema.md, templates/,
                 principles.md, docflow.md, handoff-checklist.md, onboarding.md        (из AIDevWorkflow)
                 epic-model.md, final-audit-and-process-feedback.md, schemas/          (опционально, из AIDevWorkflow)
  templates/     шаблоны артефактов по ролям (<domain>-<role>/...), в т.ч. CONTEXT.md
  epic/          README.md и INDEX.md — место для эпиков (docs/epic/<epic>/...)
  testops/       шаблоны TestOps: стратегия тестирования, merge/isolation, smoke-spec (из AIDevWorkflow)
scripts/
  ci/            валидаторы процесса (+ self-tests), lint-shell-scripts.sh, pr-report-comment-bodies.sh
  dev/           laravel-boost-mcp.sh, quality-gates.sh
  pre-commit/    pint / phpstan / eslint / run-php / run-node (обёртки для pre-commit)
templates/laravel-app/   phpstan.neon, phpstan-baseline.neon, pint.json, phpunit.xml,
                         eslint.config.js, package.scripts.json  (копируются в приложение)
project-profile.example.yaml   профиль проекта (Layer 2) — копируется в project-profile.yaml
AGENTS.example.md              шаблон AGENTS.md (Laravel Boost + Skills Activation + docker compose)
.pre-commit-config.example.yaml
```

---

## SDLC-поток: как Cursor и CI работают вместе

### 1. Конвейер агентов (Cursor)

Каждая фича — **эпик** `docs/epic/<epic>/`. Стадии (домены) задаются в `docs/process/config.yaml`:

`intake → requirements → architecture → design → contracts → backend / frontend → qa → runtime → acceptance → release`, плюс `infrastructure` (порядок 6). `acceptance-planner` стартует рано — сразу после одобрения requirements.

- На каждую стадию — **триада** агентов `.cursor/agents/<domain>-<role>.md`:
  **planner** (план в `plans/<domain>-planner/`) → **generator** (реализация/артефакты) → **auditor** (вердикт `approved | blocked | …` + матрица проверок).
- **`pipeline-orchestrator`** ведёт состояние эпика (`pipeline/state.yaml`, `events.log`), выбирает **lane** (`fast` / `standard` / `critical` / `bootstrap`) и запускает стадии по очереди. Auditor работает fail-closed (`skills/auditor-fail-closed`): нет доказательств — нет `approved`.
- **Rules** (`.cursor/rules`) — всегда-включённые/по глобам ограничения: запуск PHP/Node только через `docker compose`, deploy-local-first, долговечные shell-скрипты, коммиты документов только после согласования и т.д.
- **Skills** (`.cursor/skills`) — детальные чек-листы стадий (backend/frontend delivery, QA-gates, security, design-consistency, infra/compose/CI, vps-*). Агенты подключают их по матрице в `docs/process/rules.md`.
- Артефакты эпика (`traceability/`, `plans/`, отчёты) оформляются по шаблонам `docs/templates/` и `docs/process/templates/`.

### 2. Проверки в CI (GitHub Actions)

CI проверяет то, что агенты обязаны были сделать, и не зависит от Cursor:

| Job в `ci.yml` | Что проверяет | Скрипт / workflow |
| --- | --- | --- |
| `actionlint` | синтаксис workflows | actionlint |
| `php-quality` | Pint, PHPStan, PHPUnit, `composer audit` | `reusable-php-quality.yml` |
| `frontend-quality` | ESLint, Vite build, тесты | `reusable-frontend-quality.yml` |
| `pipeline-auditors` (только PR) | вердикты auditor'ов, матрицы, traceability, полнота требований, приёмка, data spec, UI-линт добавленных строк по диффу к базовой ветке | `scripts/ci/validate-pipeline-auditors.py`, `validate-traceability.py`, `validate-requirements-coverage.py`, `validate-acceptance.py`, `validate-data-spec.py`, `ui-static-lint.py` |
| `process-kit` | полнота Layer 1 + self-tests валидаторов, `model:` агентов по `model-routing.yaml` | `scripts/ci/validate-process-kit.py --run-self-tests` |
| `project-profile-lint` | схема `project-profile.yaml` (no-op без файла) | `scripts/ci/project-profile-lint.py` |
| `compose-config` | `docker compose config` для `docker-compose*.yml` (no-op без файлов) | — |
| `shell-lint` | shellcheck для `scripts/` и `.cursor/scripts/` | `scripts/ci/lint-shell-scripts.sh` |
| `pipeline-auditors` (шаг) | содержание отчётов аудиторов: нет approved без доказательств | `scripts/ci/validate-audit-reports.py` |
| `process-kit` (шаги) | actions закреплены по SHA; бюджет токенов (warning); self-tests хуков и `next-wave.py` | `check-actions-pinned.py`, `token-baseline.py --check` |
| `security` (`security.yml`) | секреты в PR/истории | `reusable-gitleaks.yml`, `.gitleaks.toml` |
| `visual-screenshots` (опц.) | визуальные базлайны; включается `vars.ENABLE_VISUAL_SCREENSHOTS=true` | `scripts/ci/check-visual-baselines-present.sh` |

`pr-report-comments.yml` публикует в PR отдельные комментарии по секциям отчёта закрытия (`docs/templates/release-planner/plan-pr-dev-closure.md`) — маркеры `sdlc-pr-report`.

**Принцип R5 (bootstrap):** job'ы, которым нужны отсутствующие файлы (compose, profile, `package.json`, `composer.json`), — зелёные no-op, пока файлы не появятся. Поэтому кит можно подключать к пустому репозиторию, а гейты «включаются» по мере роста проекта.

### 3. Сквозная связка

```
ТЗ/запрос → Cursor: orchestrator → triad по стадиям → артефакты в docs/epic/<epic>/
         → PR в <integration-branch> → CI: качество кода + валидаторы процесса
         → pr-report-comments: отчёт закрытия → ревью человека (PO eye) → merge
```

Handoff разработчику после merge traceability: `docs/process/handoff-to-dev.md`.

---

## Как подключить к новому Laravel+Vue репозиторию

1. **Скопируйте** в корень репозитория:
   ```bash
   cp -r .cursor .github docs scripts templates /path/to/repo/
   cp project-profile.example.yaml /path/to/repo/project-profile.yaml
   cp .pre-commit-config.example.yaml /path/to/repo/.pre-commit-config.yaml   # опционально
   ```
   (`README.md` кита не копируйте. Если у вас уже есть `docs/` или `scripts/` — сливайте.)
2. **`project-profile.yaml`** — заполните `project`, `stack` (в т.ч. `app_dir`), `compose.*` (имена сервисов/контейнеров), `ci.blocking_jobs`, `qa.*`; `remote.model: none`, если нет стендов. Схема: `docs/process/project-profile-schema.md`; проверка: `python3 scripts/ci/project-profile-lint.py`.
3. **`AGENTS.md`** — выполните `php artisan boost:install` и добавьте секции Docker Compose / Skills Activation из `AGENTS.example.md` (подставьте `<app-container>`, `<node-container>`).
4. **Конфиги приложения** — из `templates/laravel-app/` скопируйте в каталог приложения (по умолчанию `src/`): `phpstan.neon`, `phpstan-baseline.neon`, `pint.json`, `phpunit.xml`, `eslint.config.js`; добавьте скрипты/devDependencies из `package.scripts.json`. Поставьте `larastan/larastan`, `laravel/pint`, `eslint` и плагины Vue.
5. **CI** — в `.github/workflows/ci.yml` поправьте `working_directory` (по умолчанию `src`), версии PHP/Node, список веток; те же ветки — в `pr-report-comments.yml` (`APP_DIR` там же). Включите branch protection и required checks (`PHP quality`, `Frontend quality`, `pipeline-auditors`, `process-kit` …) для интегр. ветки.
6. **Интеграционная ветка.** Кит по умолчанию предполагает `dev` как интеграционную (+ `main` как релизную). Если у вас иначе — замените `dev` в `ci.yml`, `pr-report-comments.yml`, `rules/deploy-local-first.mdc`, `rules/shell-scripts-durable.mdc` и в шаблонах.
7. **Cursor.** Проверьте `.cursor/environment.json` (имя, порты) и `.cursor/scripts/*` (`APP_DIR`, compose). MCP: Laravel Boost через `scripts/dev/laravel-boost-mcp.sh`, Playwright MCP на `localhost:8931` — запуск `scripts/dev/playwright-mcp.sh` (headless, только 127.0.0.1, версия закреплена).
8. **Стартовый эпик.** Создайте `docs/epic/platform-bootstrap/` с `lane: bootstrap` (см. `docs/process/process-kit-manifest.md` — «First 5 PRs») и добавьте строку в `docs/epic/INDEX.md`.
9. Локальная проверка: `python3 scripts/ci/validate-process-kit.py --run-self-tests`, `actionlint`, `bash scripts/ci/lint-shell-scripts.sh`.

### Ожидаемый layout

```
<repo>/
  src/                      # Laravel + Vue/Inertia (composer.json, package.json, vite.config.*, tests/)
  docker-compose.yml        # сервисы app, node, nginx, db ... (имена — в project-profile.yaml)
  project-profile.yaml
  docs/epic/<epic>/         # артефакты эпиков
  tests/smoke/<epic>/       # Playwright smoke (если используются)
```

Раздельный backend/frontend: `working_directory: backend` / `frontend` (пример закомментирован в `ci.yml`), `stack.app_dir` в профиле и `APP_DIR` в скриптах — согласовать.

### Входы reusable workflows (`workflow_call`)

**`reusable-php-quality.yml`**

| Input | Default | Назначение |
| --- | --- | --- |
| `working_directory` | `src` | каталог с `composer.json` |
| `php_version` | `8.4` | версия PHP |
| `php_extensions` | mbstring, xml, dom, curl, bcmath, intl, zip, sqlite3, … | расширения для `setup-php` |
| `run_tests` / `test_command` | `true` / `php artisan test --compact` | PHPUnit |
| `run_pint` | `true` | `pint --test` |
| `run_phpstan` / `phpstan_memory_limit` | `true` / `2G` | PHPStan (Larastan) |
| `run_composer_audit` | `true` | `composer audit` |
| `extra_check_script` | пусто | проектный доп. гейт (скрипт от корня репо) |

**`reusable-frontend-quality.yml`**

| Input | Default | Назначение |
| --- | --- | --- |
| `working_directory` | `src` | каталог с `package.json` |
| `node_version` | `22` | версия Node |
| `run_lint` / `lint_script` | `true` / `lint` | npm-скрипт линтера |
| `run_build` / `build_script` | `true` / `build` | сборка Vite |
| `run_tests` / `test_script` | `false` / `test` | unit-тесты фронта |
| `extra_check_script` | пусто | проектный доп. гейт |

Точные значения по умолчанию — в `inputs:` самих файлов. Без `composer.json` / `package.json` workflow — no-op.

---

## Что обобщено, а что скопировано как есть

**Скопировано как есть (Layer 1 — ядро):** структура триад и orchestrator; `docs/process/*` (кроме проектных примеров); валидаторы `scripts/ci/*.py` и их тесты; общие навыки (`auditor-fail-closed`, `triad-agent-governance`, `planner-scope-guardrails`, `laravel-best-practices`, `vue-*`, `tailwindcss-development`, `fortify-development`, `qa-*`, `contracts-quality-gate` и др.); правила `docs-commit-after-agreement`, `frontend-cache-clear`, `tailwind-canonical-classes`; `mcp.json`.

**Обобщено (Layer 2 — параметризовано через `project-profile.yaml`):** имена compose-сервисов/контейнеров, `APP_DIR`, интеграционная ветка, remote/VPS-параметры, QA-пути; `ensure-docker.sh`/`install.sh`/`start.sh`/`prepare-env.sh` (минимальный `.env`-шаблон без реальных значений); `reusable-*.yml` (входы вместо хардкода); `ci.yml` (пример-вызов, guarded-job'ы); `pr-report-comments.yml`; pre-commit обёртки; навыки qa/infra/vps/design/frontend (проектные термины заменены плейсхолдерами); `AGENTS.example.md`; правило поиска `search-index-full-rebuild.mdc` (общая версия вместо правила под конкретный движок); `artifact_gates.effective_at` = эпоха (гейты действуют с первого дня).

**Намеренно не включено (специфика исходного проекта):** деплой/релиз/мониторинг/sshd/sops-скрипты и их тесты, проверки nginx security headers и SOPS-секретов, job'ы legacy-ETL, дрейф дизайн-токенов конкретной админки, правила по конкретной таблице админки и по конкретному поисковому движку, заметки/история роллаута (`docs/process/notes/`), номера PR и даты из истории проекта, Layer 3 (дизайн-система, compose-файлы, `docs/platform/**`, `docs/testops/**`), реальные `project-profile.yaml` и `AGENTS.md` (вместо них — `*.example.*`), `APP_KEY`/проектные env в `phpunit.xml`.

### Упоминается, но не поставляется (создайте при необходимости)

`docs/platform/design-system/**` (READ_INDEX, recipes, concept — для навыков `design-*`), `docs/testops/**`, `docs/arch/` (`ARCHITECTURE_VISION.md`, `ADR.md`), `scripts/deploy/**` и `scripts/server/**` (навыки `vps-*`), `api/bruno/` (правило `bruno-sync`), `docker-compose*.yml`, `tests/smoke/**`.

### Опциональные компоненты

Filament-админка (`docs/process/admin-panel-screens.md`, правила ADM-*), Bruno-коллекция, Figma-интеграция в design-агентах, ReportPortal/TestOps, навыки `vps-*` и `observability-platform-gate` (пропустить при `remote.model: none`), правило поискового индекса, visual-screenshots job.

---

## Что пришло из AIDevWorkflow

[`vgurov-dev/AIDevWorkflow`](https://github.com/vgurov-dev/AIDevWorkflow) (v0.6.0) — приватный stack-agnostic фреймворк, эволюционировавший из того же RivProject: абстрактные «core»-политики вместо Laravel-специфики, Python-CLI, SkillFactory (генерация стековых скиллов из профиля), адаптеры Cursor/Claude/Opencode. Кит остаётся **Cursor-native и Laravel/Vue-конкретным**; из AIDevWorkflow перенесено только то, что полезно без CLI и генерации.

**Добавлено (новое):**

| Что | Где |
| --- | --- |
| 8 абстрактных policy-скиллов: `epic-recognition`, `intake-bootstrap`, `requirements-discovery-pack`, `architecture-threat-boundaries`, `architecture-nfr-profile`, `implementation-contract-safety`, `change-integration`, `platform-security-baseline` (с секцией «Laravel + Vue mapping») | `.cursor/skills/`, подключены в `rules.md`, агентов и `AGENTS.example.md` |
| Принципы и журнал решений (D-xx), doc-flow, handoff-чеклист (preflight ролей, owner touchpoints, PR-wave separation), onboarding | `docs/process/{principles,docflow,handoff-checklist,onboarding}.md` |
| Модель epic → increment, recognition gate, charter/registry (опционально) | `docs/process/epic-model.md`, шаблоны `epic-charter.md`, `epic-index.md`, `recognition.yaml` |
| Frozen candidate, final audit, неизменяемые риски + отдельные dispositions, process observations / feedback loop (опционально) | `docs/process/final-audit-and-process-feedback.md`, шаблоны `risk*.yaml`, `process-observation*.yaml`, `final-audit-review.yaml`, `evidence-manifest.yaml`, `process-report*` |
| JSON Schemas для этих артефактов (проверены на шаблонах) | `docs/process/schemas/` |
| TestOps-шаблоны (strategy, merge/isolation, smoke-spec) | `docs/testops/` |
| Шаблон `CONTEXT.md` (discovery pack) | `docs/templates/requirements-planner/context.md` |
| Проверка целостности `.cursor`: имена/описания skills и agents, все ссылки `.cursor/skills/<x>` существуют | `scripts/ci/validate-process-kit.py` (job `process-kit`) |

**Слито в существующие скиллы:** `auditor-fail-closed` (acceptance + failure protocol), `qa-contract-verification`, `qa-nfr-checks`, `qa-regression-smoke-pack`, `qa-testing-workflow` (production-parity: БД как в проде, `uiState=error`, QA run evidence), `release-risk-closure` (immutable risk + отдельный disposition), `triad-agent-governance` (приоритет core-политики над проектными скиллами). У AIDevWorkflow более абстрактные версии `contracts-quality-gate`, `planner-scope-guardrails`, `runtime-evidence-pack`, `ux-heuristic-audit`, `visual-qa-gate`, `mockup-element-sverka` (в Stage 1 слит в `design-audit`), `requirements-management`, `pipeline-architecture-governance`, `architecture-decision-engine`, `qa-bootstrap-gate`, `pre-commit-quality-gates`, `ui-*` — в ките оставлены более подробные Laravel/Vue-версии (по размеру и содержанию они богаче; новых политик в абстрактных версиях не найдено сверх уже слитого).

**Намеренно не перенесено:** `automation/aidewf.py` (CLI на 2500 строк: init/generate/sync/check) и `skillfactory/` — это инструментарий другой архитектуры (вендоринг + генерация скиллов + adapters), дублирует валидаторы кита; `adapters/` (Claude/Opencode); `schemas/` `state/event/manifest/lock/installation-state/project-profile` (привязаны к CLI и модели client/deployment-инстансов); `modules/traceability` (упрощённая матрица — в ките более полная реализация `traceability.md` + `validate-traceability.py`); `onboarding/MIGRATION_FROM_RIVPROJECT.md`, `UPGRADE.md`, `adapters/reference/riv` (специфика миграции). Доменная модель AIDevWorkflow (`client`/`deployment`/`workflow`/`final_audit` как волны и instance-state) в `config.yaml` кита **не** вносилась — это потребовало бы переписать валидаторы; идеи доступны как опциональные модули.

---

## Хуки, guard'ы и валидаторы (этап 0)

Дисциплину агентов дополняют проверки, которые не зависят от «памяти» модели. Подробно: [`docs/process/hooks-and-guards.md`](docs/process/hooks-and-guards.md).

- **Хуки Cursor** (`.cursor/hooks.json` → `.cursor/hooks/sdlc_hooks.py`) работают в локальном Cursor **и в cloud agents** (там запускаются только command-хуки проекта; `sessionStart/sessionEnd`, MCP- и prompt-хуки недоступны и не используются). Якорь роли «ты оркестратор — делегируй, не пиши код» вставляется через `postToolUse.additional_context` (контракт Cursor не даёт делать это в `beforeSubmitPrompt`/`subagentStart`): на первом вызове хода, после `preCompact` и каждые 25 вызовов. `stop` требует, чтобы `state.yaml` и `events.log` эпика были обновлены в этом ходе, иначе автоматически уходит follow-up; `subagentStop` не принимает пустой отчёт аудитора; `beforeShellExecution`/`beforeReadFile` блокируют опасные команды, секреты, prod-хосты и push в защищённые ветки (агенты работают только с dev).
- **`.cursor/scripts/next-wave.py --epic <epic>`** — следующая волна из `config.yaml` + `state.yaml` + `events.log` (lane, порядок, `parallel_with`, hard-gates, ремедиация после `rejected`, решения по scope, дрейф `current_stage`).
- **`scripts/ci/validate-audit-reports.py`** — `approved` без конкретных доказательств, с неоценёнными строками чек-листа, без выполненных команд или с «нулём findings без checklist» — ошибка CI.
- **gitleaks** (`security.yml`, `.gitleaks.toml`, pre-commit-хук), **pin actions по SHA** (`check-actions-pinned.py`, Dependabot), **`.cursor/sandbox.json`** (для cloud agents egress настраивается в дашборде — см. документ), **бюджет токенов** ([`docs/process/token-baseline.md`](docs/process/token-baseline.md), `scripts/ci/token-baseline.py`).

## Валидация кита

- `actionlint` по `.github/workflows/*.yml` — без замечаний;
- `shellcheck` через `scripts/ci/lint-shell-scripts.sh`; `bash -n` для всех `.sh`;
- self-tests валидаторов и целостность `.cursor` (frontmatter, ссылки на skills): `python3 scripts/ci/validate-process-kit.py --run-self-tests`;
- JSON (`.cursor/mcp.json`, `.cursor/environment.json`, `templates/laravel-app/*.json`) — валидны.
