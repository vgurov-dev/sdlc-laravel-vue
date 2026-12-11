# Чек-лист приёмки — `<epic>`

Шаблон: `docs/templates/acceptance-planner/acceptance-checklist.md` · Скилл: `.cursor/skills/acceptance-verification/SKILL.md` · Процесс: `docs/process/acceptance.md`

| Поле | Значение |
| --- | --- |
| Эпик | `<epic>` |
| Заморожен | `<ISO-8601>` (после `requirements-auditor` → approved) |
| Источник | `REQUIREMENTS.md` @ `<git sha>`, `traceability/source-inventory.md` |
| Автор | acceptance-planner |

## Чек-лист

Формулировка — **дословно** из источника (не пересказ). Одна проверяемая фраза = одна строка. Колонки читает `scripts/ci/validate-acceptance.py` и `validate-requirements-coverage.py` — не переименовывать.

| ACC-ID | Req IDs | Priority | Criterion | How verified | Tests |
| --- | --- | --- | --- | --- | --- |
| ACC-001 | FR-1.1, SRC-001 | P0 | «Полная формулировка требования из ТЗ» | Playwright на стенде + скриншот | SM-XX-01 |
| ACC-002 | FR-1.2 | P1 | «Колонки таблицы: Дата, Сумма, Статус — в этом порядке» | PHPUnit + стенд | IT-XX-02 |

### Микро-требования (проверено, что включены)

- [ ] тексты/подписи кнопок и заголовков
- [ ] порядок колонок/полей, сортировки по умолчанию
- [ ] форматы (дата, деньги, телефон), дефолты, лимиты
- [ ] тексты пустых состояний и ошибок валидации

## Журнал изменений после заморозки

Только со ссылкой на решение PO.

| Дата | ACC-ID | Изменение | Решение PO |
| --- | --- | --- | --- |
