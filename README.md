# sdlc-laravel-vue

Переиспользуемый **SDLC-кит для проектов на Laravel + Vue (Inertia)**: агенты, правила и навыки Cursor, процессные документы, шаблоны артефактов и GitHub Actions, которые вместе образуют управляемый конвейер «требования → архитектура → дизайн → контракты → backend/frontend → QA → runtime → релиз».

Кит выделен из рабочего проекта и обобщён: проектные названия, доменные термины, пути, URL и имена секретов заменены на нейтральные формулировки или помечены плейсхолдерами (`<project-name>`, `<app-container>`, `<integration-branch>`, `<search-service>` и т.п.). Секретов и токенов в ките нет.

---

## Что внутри

```
.cursor/
  agents/        37 агентов: триады planner / generator / auditor по доменам + pipeline-orchestrator
                 + on-demand (skill-factory, frontend-designer-coder, visual-qa-reviewer)
  rules/         10 правил Cursor (.mdc): docker compose, deploy-local-first, shell-scripts-durable, ...
  skills/        55 навыков (SKILL.md): Laravel/Vue delivery, QA, security, design, infra, CI
  scripts/       ensure-docker.sh, install.sh, start.sh, prepare-env.sh  (окружение Cursor / Cloud Agent)
  mcp.json       MCP: Laravel Boost + Playwright (без секретов)
  environment.json   конфигурация окружения Cursor (порты app 8080, vite 5173)
.github/workflows/
  ci.yml                       пример вызывающего workflow для Laravel backend + Vue frontend
  reusable-php-quality.yml     workflow_call: Pint, PHPStan, PHPUnit, composer audit
  reusable-frontend-quality.yml  workflow_call: ESLint, Vite build, (опц.) тесты
  pr-report-comments.yml       комментарии к PR по секциям отчёта закрытия
docs/
  process/       SSOT процесса: config.yaml (lanes, hard gates), pipeline.md, rules.md, glossary.md,
                 context-map.md, traceability.md, handoff-to-dev.md, infrastructure-triad.md,
                 admin-panel-screens.md, process-kit-manifest.md, project-profile-schema.md, templates/
  templates/     шаблоны артефактов по ролям (<domain>-<role>/...)
  epic/          README.md и INDEX.md — место для эпиков (docs/epic/<epic>/...)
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

`intake → requirements → architecture → design → contracts → backend / frontend → qa → runtime → release`, плюс `infrastructure` (порядок 6).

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
| `pipeline-auditors` (только PR) | вердикты auditor'ов, матрицы, traceability по диффу к базовой ветке | `scripts/ci/validate-pipeline-auditors.py`, `validate-traceability.py` |
| `process-kit` | полнота Layer 1 + self-tests валидаторов | `scripts/ci/validate-process-kit.py --run-self-tests` |
| `project-profile-lint` | схема `project-profile.yaml` (no-op без файла) | `scripts/ci/project-profile-lint.py` |
| `compose-config` | `docker compose config` для `docker-compose*.yml` (no-op без файлов) | — |
| `shell-lint` | shellcheck для `scripts/` и `.cursor/scripts/` | `scripts/ci/lint-shell-scripts.sh` |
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
7. **Cursor.** Проверьте `.cursor/environment.json` (имя, порты) и `.cursor/scripts/*` (`APP_DIR`, compose). MCP: Laravel Boost через `scripts/dev/laravel-boost-mcp.sh`, Playwright MCP на `localhost:8931`.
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

## Валидация кита

- `actionlint` по `.github/workflows/*.yml` — без замечаний;
- `shellcheck` через `scripts/ci/lint-shell-scripts.sh`; `bash -n` для всех `.sh`;
- self-tests валидаторов: `python3 scripts/ci/validate-process-kit.py --run-self-tests`;
- JSON (`.cursor/mcp.json`, `.cursor/environment.json`, `templates/laravel-app/*.json`) — валидны.
