# Отчёт приёмки — `<epic>`

Шаблон: `docs/templates/acceptance-generator/acceptance-report.md` · Чек-лист: `plans/acceptance-planner/acceptance-checklist.md`

| Поле | Значение |
| --- | --- |
| Эпик | `<epic>` |
| Git SHA стенда | `<sha>` (тот же, что у QA) |
| Стенд | compose dev (`docker compose ps` приложен) |
| Дата | `<ISO-8601>` |

## Результаты

Статусы: `implemented` · `partial` · `not_implemented` · `not_verified` · `disputed`. «Результат», «Разрыв» и «Доказательство» — разные колонки. Доказательство должно резолвиться машинно: ID теста из traceability-matrix, путь в репозитории, SHA коммита или URL.

| ACC-ID | Status | Result | Gap | Evidence |
| --- | --- | --- | --- | --- |
| ACC-001 | implemented | Фильтр скрывает снятые с продажи позиции | — | `SM-XX-01` pass, `docs/epic/<epic>/plans/acceptance-generator/evidence/acc-001.png` |
| ACC-002 | partial | Колонки есть, порядок другой | Сумма и Статус переставлены; PO: Q-007 | `IT-XX-02`, `docs/epic/<epic>/plans/acceptance-generator/evidence/acc-002.png` |

## Known problems

Всё, что замечено, но не исправлено или не проверено (скрытое и найденное позже = инцидент процесса).

- …
