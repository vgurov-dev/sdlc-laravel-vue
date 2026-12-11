# Стадия Acceptance (приёмка)

**Зачем.** Аудиторы стадий дают `approved`, но мелкие требования (порядок колонок, формат, подпись) теряются, когда генератор пересказывает источник своими словами. Приёмка — отдельная стадия с триадой и двумя точками во времени. Она сверяет результат с замороженным списком требований и ничего не чинит сама.

## Где в конвейере

| Когда | Роль | Артефакт |
| --- | --- | --- |
| сразу после `requirements-auditor` → approved (ранний planner, `planner_after: requirements` в `config.yaml`) | `acceptance-planner` | `plans/acceptance-planner/acceptance-checklist.md` |
| order 10: после runtime, до release | `acceptance-generator` | `plans/acceptance-generator/acceptance-report.md` (+ `customer-remarks-registry.md`) |
| там же | `acceptance-auditor` | `plans/acceptance-auditor/audit-notes.md` (ACA-01…05) |
| после правок | та же триада | reverify-волна только по разрывам |

- Lanes: `standard`/`critical` — required; `fast` — optional (решение оркестратора, `scope_overrides.acceptance`); `bootstrap` — optional.
- `hard_gates`: `release` не стартует без `acceptance-auditor` → approved (`unless_stage_skipped: acceptance`).
- Артефактные гейты CI: `acceptance-checklist`, `acceptance-report` (триггер `acceptance-auditor`).
- `next-wave.py` сам добавляет `acceptance-planner` в текущую волну, как только requirements одобрены (поле `early: true` в шаге).
- Эпики, начатые до внедрения кита, — `scope_overrides.acceptance: skipped` с причиной в `events.log`.

## Детерминированные проверки

| Скрипт | Что ловит |
| --- | --- |
| `scripts/ci/src-inventory.py` | режет сырое ТЗ на атомарные фразы `SRC-NNN` с цитатой (делает код, а не агент); сохраняет уже проставленные маппинги |
| `scripts/ci/validate-requirements-coverage.py` | каждый SRC → FR/NFR/вне скоупа/вопрос; каждый FR/NFR → строка матрицы; каждая строка матрицы (все tier, не только P0) → тест или waiver; каждый FR/NFR → строка чек-листа приёмки; фантомные ID в чек-листе |
| `scripts/ci/validate-acceptance.py` | у каждой строки чек-листа есть строка отчёта; валидный статус; доказательство резолвится (путь существует / тест есть в матрице / SHA / URL); P0 `not_verified`/`not_implemented` = fail; `partial`/`disputed` на P0 только со ссылкой на решение PO; открытые замечания без owner |

Стадии `validate-requirements-coverage.py --stage`: `requirements` (SRC + матрица), `acceptance-plan` (+ чек-лист), `qa` (+ тесты для всех строк), `acceptance` (всё). Без `--stage` стадия выводится из `events.log`.

## Статусы строки

`implemented` · `partial` · `not_implemented` · `not_verified` · `disputed` (спор с PO, обязательна ссылка `Q-NNN`).

## Запреты

- Приёмка не правит код и не открывает волны реализации без PO.
- Пустой `approved` невозможен: CI-правило A10 требует раздел «Not checked / Unknowns», P0 в нём запрещает approved.
