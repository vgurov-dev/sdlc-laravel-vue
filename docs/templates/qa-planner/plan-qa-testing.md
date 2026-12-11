# Шаблон: план тестирования (роль `qa-planner`)

Используй как основу для `docs/epic/<epic>/plans/qa-planner/<feature-name>.md`. Детальные кейсы — шаблон `plan-qa-detailed-cases.md`.

**Canonical path:** `docs/epic/<epic>/plans/qa-planner/` only. **Deprecated:** `docs/feature/<name>/plans/qa-planner/` — do not create; not SSOT.

**Traceability SSOT:** `docs/epic/<epic>/traceability/traceability-matrix.yaml` + PO mirror `test-requirements-traceability.md` (шаблон в этой папке). Process: `docs/process/traceability.md`.

## Метаданные

| Поле | Значение |
|------|----------|
| Фича | `<feature-name>` |
| Epic | `<epic-kebab-case>` |
| Дата | |

## Входы (только из `docs/`)

- `docs/epic/<epic>/traceability/*` (UC, BR, FR catalog, NFR, matrix, waivers)
- `docs/epic/<epic>/REQUIREMENTS.md` (индекс, open questions)
- `docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md` (PO sign-off)
- `docs/testops/smoke-specs/<epic>.md` (draft или approved)
- `docs/testops/e2e-regression-specs/<epic>.md` (when `layer: e2e-regression` rows exist)
- `docs/epic/<epic>/plans/contracts-generator/`
- Релевантные `frontend-generator/`, `backend-generator/`, `design-planner/`

## Уровни и объём (automated only)

| Layer | Объект | Tier | Path | ReportPortal |
|-------|--------|------|------|--------------|
| `integration` | API / Inertia / DB | P0/P1 | `src/tests/Feature/` | no (CI) |
| `unit` | Oracles, parsers | P0/P1 | `src/tests/Unit/` | no (CI) |
| `smoke` | Happy-path browser/HTTP | P0 | `tests/smoke/<epic>/` | yes (TestOps) |
| `e2e-regression` | Extended UI journeys | P1+ | `tests/e2e/<epic>/` | yes (TestOps, planned) |
| `bootstrap` | BQA-* platform gate | P0 | commands + profile | n/a |

**Deprecated alias:** `feature` = `integration` (path `src/tests/Feature/`). New plans use `integration` / `@layer:integration`. ETL = `integration`/`unit` around import/index, not fake UI.

**Exploratory** Playwright MCP — поиск багов; **не** слой покрытия и **не** evidence для PO.

**Test IDs:** новые строки матрицы — `IT-*` (PHPUnit Feature, layer `integration`), `SM-*` (smoke), `REG-*` (e2e). Не создавать `SMK-*`, `FT-*`, `TC-001`, `MS-*`, `GAP-Q-*`. SSOT: `docs/process/traceability.md` §2, `docs/process/glossary.md`.

## Среда прогона (обязательно)

**Первичный прогон:** окружение Cursor (Cloud Agents / Cursor env этого репозитория) на ветке PR. PHPUnit (`src/tests`) и утверждённый Playwright smoke — по этому плану.

**Evidence (отчёт QA + комментарий или секция в теле PR):** имя среды, git SHA, команды, счётчики pass/fail или excerpt лога. Без этого `qa-auditor` → `blocked` / `rejected`. «Прогнали на стенде» — не evidence.

**Общий VPS / docker compose на staging** — опционально сверху, не замена.

**CI:** GitHub Actions не требует E2E/Playwright. PHPUnit `unit`/`integration` в CI остаётся; зелёный CI не заменяет пак evidence из Cursor env.

Запрещено пропускать автотесты, потому что compose уже поднят на стенде.

## Трассировка

Полная таблица — в `test-requirements-traceability.md` и `traceability-matrix.yaml`. Здесь — только стратегия и ссылки.

Синхронизировать перед sign-off: `python3 scripts/ci/validate-traceability.py --matrix docs/epic/<epic>/traceability/traceability-matrix.yaml`.

## Матрица авторизации (authz matrix)

Обязательна для фич с **mutating** HTTP (POST, PUT, PATCH, DELETE). Одна строка на endpoint.

| Endpoint (method + path) | Ресурс / owner | Guest | Чужой пользователь | Авторизованный владелец | Авто-тест (обязательно) |
|--------------------------|----------------|-------|--------------------|-------------------------|-------------------------|
| `POST /profile/imports` | `ImportJob` → `user_id` | 401/redirect | 403/404 | 201/2xx | `Tests\Feature\…::test_guest_cannot_import` |
| | | | | | |

Правила:

- **Guest** и **чужой пользователь** — обязательные негативные сценарии (см. `application-security-gate`).
- Согласовать с policies/gates в `contracts-generator` и коде `backend-generator`.
- Колонка «Авто-тест» — **всегда** PHPUnit `Class::method`; ручные шаги не допускаются.
- `qa-generator` реализует; `qa-auditor` сверяет строки с тестами.

## Загрузки файлов и асинхронные задачи (если применимо)

Для фич с **upload** + **очередью/статусом** в плане обязательно:

- **Automated UI check:** после успешного ответа сервера (201/accept) — `integration` test on Inertia props (`src/tests/Feature/`) **или** smoke с visible assertion (список обновился, строка статуса видна).
- Зафиксировать **GAP-*** в matrix, если очередь есть в API, а UI не синхронизируется — **не** «проверим руками».
- Ошибки валидации (422) — assert в `integration` или smoke на видимое сообщение в UI.

## Риски и блокеры

## Согласование

**Статус:** черновик / согласовано (дата).

PO sign-off: `approvals.qa_plan: approved` после sanity на traceability package. Затем — `qa-generator` по `docs/process/pipeline.md`.
