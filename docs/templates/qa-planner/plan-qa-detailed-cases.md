# Шаблон: детальные тест-кейсы (роль `qa-planner`)

Используй как основу для `docs/epic/<epic>/plans/qa-planner/detailed-cases.md` (или согласованного имени).

**Canonical path:** `docs/epic/<epic>/plans/qa-planner/` only. **Deprecated:** `docs/feature/<name>/plans/qa-planner/` — do not create; not SSOT.

## Метаданные

| Поле | Значение |
|------|----------|
| Фича | `<feature-name>` |
| Связанный план тестирования | `docs/epic/<epic>/plans/qa-planner/<feature-name>.md` |
| Дата | |

## Кейсы

Use matrix ids from `docs/process/traceability.md` §2 (`IT-*` / `SM-*` / `REG-*`). **Do not** number cases as `TC-001`. **Do not** use `MS-*` as coverage. Historical `FT-*` / `SMK-*` stay only when copying an existing row.

**Layer:** PHPUnit HTTP/API/jobs = `integration` (`src/tests/Feature/`). `feature` is a deprecated alias — do not use it as a second layer name in new cases. Unit = `unit`. Smoke = `smoke`. Do not use `MS-*` as coverage.

### TC-001: …

### IT-CAT-01: empty query returns initial UI (PHPUnit Feature)

- **Layer:** `integration` (alias `feature`) — `src/tests/Feature/`
- **Given:** …
- **When:** …
- **Then:** …
- **Связь:** `UC-CAT-…` / `AC-1`, FR-…

### SM-CF-01: grouped cards visible (smoke)

- **Layer:** `smoke` — `tests/smoke/<epic>/`
- **Given:** …
- **When:** …
- **Then:** …
- **Связь:** `UC-…` / `AC-1`, FR-…

_(добавляй `IT-*` / `SM-*` / `REG-*` по слою; Unit-кейсы могут быть без `tests[].id`)_

## Согласование

**Статус:** черновик / согласовано (дата).
