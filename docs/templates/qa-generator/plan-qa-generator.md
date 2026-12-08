# Шаблон: QA execution / автотесты (роль `qa-generator`)

Используй как основу для заметок под `docs/epic/<epic>/plans/qa-generator/` (если нужно фиксировать покрытие/пробелы).

**Plan input:** `docs/epic/<epic>/plans/qa-planner/` only. **Deprecated:** `docs/feature/<name>/plans/qa-planner/` — do not read as SSOT.

## Метаданные

| Поле | Значение |
|------|----------|
| Фича | `<feature-name>` |
| Дата | |
| Стек | PHPUnit (Laravel) |

## Входы (канон)

- `docs/epic/<epic>/plans/qa-planner/<feature-name>.md`
- `docs/epic/<epic>/plans/qa-planner/detailed-cases.md` (если есть)
- `docs/epic/<epic>/plans/contracts-generator/`
- `docs/epic/<epic>/REQUIREMENTS.md`

## План генерации тестов

- Какие кейсы покрываем (ссылки на AC/UC/кейсы из QA docs)
- Какие тесты будут `integration` (`src/tests/Feature/`) vs `unit` (`src/tests/Unit/`). `feature` is a deprecated alias of `integration` — not a third layer.

## Матрица трассировки

| QA case / AC / UC | Test file | Test method | Статус |
|-------------------|-----------|-------------|--------|
| | | | draft / done |

## Риски и пробелы

- Что не покрыто и почему (нужно уточнение, нет стабильного контракта, нет тестовых данных)

## Evidence прогона (обязательно)

Первичный прогон — **окружение Cursor** на ветке PR. Не заменять стендом/VPS.

| Поле | Значение |
|------|----------|
| Имя среды | Cursor env / Cloud Agent |
| Git SHA | `git rev-parse HEAD` |
| Команды | `docker compose exec app php artisan test --compact …` / `make smoke-epic EPIC=…` |
| Результат | pass/fail counts или excerpt лога |
| PR | комментарий или секция в теле PR с тем же паком |

Без этой таблицы `qa-auditor` → `blocked`. «Прогнали на стенде» — не evidence. GitHub Actions не требует E2E.

## Согласование

**Статус:** черновик / согласовано (дата).
