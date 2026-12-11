---
name: runtime-evidence-pack
description: Runtime triad skill for evidence-based compose and integration verification, including backend/frontend runtime checks and DB-impact safety validation.
---

# Runtime Evidence Pack

## Trigger

Activate for runtime domain execution and whenever compose/runtime integration risk is non-trivial.

## Target roles

- `runtime-planner`
- `runtime-generator`
- `runtime-auditor`

## Workflow

1. Define runtime verification scope and evidence checklist.
2. Execute compose/runtime checks and collect evidence artifacts.
3. Validate backend/frontend integration signals.
4. Add DB-impact evidence when migrations/indexes changed.
5. Produce audit-ready runtime verdict.

## Output contract

- `docs/modules/<module>/increments/<NNN>/brief.md` § runtime; evidence logs = CI artifacts
- Evidence links in handoff packet.

## Must

- Record reproducible commands and outcomes.
- Separate healthy/failed/blocked checks.
- Include DB-safety evidence for schema/index changes.

## Must Not

- Claim runtime health without evidence.
- Hide intermittent failures.
- Collapse frontend/backend/runtime checks into one vague statement.

## Acceptance Checks

- Compose health evidence exists.
- Backend/frontend integration checks are documented.
- Runtime auditor can reproduce verdict from evidence.

## Borderline Cases

- Partial environment availability may pass only as `blocked` with explicit dependency.
- Flaky check may pass only with compensating check and risk note.

## Failure / Blocked Response

- Missing runtime prerequisites -> `blocked`.
- Runtime regression without mitigation path -> `failed`.

## References

- https://docs.docker.com/compose/how-tos/startup-order/
- https://sre.google/sre-book/service-best-practices/

---

## Примеры evidence (что писать в `brief.md` § runtime / CI artifacts)

### Пример: блок «команды и результат»

```markdown
## Evidence: compose health
- Команда: `docker compose ps` (из корня репозитория)
- Ожидание: сервисы `app`, `db` — State `running` / `healthy` если healthcheck задан.
- Факт: 2026-04-14 12:00 — `app` Up, `db` healthy (лог: см. `events.log` или вставь вывод).

## Evidence: приложение отвечает
- Команда: `docker compose exec app php artisan about`
- Факт: Laravel 13.x, environment local — ok.
```

### Пример: DB-impact (если менялись миграции)

```markdown
## DB safety
- Миграции: `2026_04_14_000001_create_exports_table.php`
- Проверка: `docker compose exec app php artisan migrate:status` — Ran
- Откат: `down()` удаляет только `exports`; нет destructive drop на существующих таблицах.
```

### Пример: слабые зоны и рекомендации к prod (для аудита)

```markdown
## Weaknesses / ops notes
- Локально Redis single-node — в prod нужен persistence/AOF или managed Redis.
- `APP_DEBUG=true` в `.env` — **запрещено** в prod; в CI проверить `APP_DEBUG=false`.
```

### Пример: когда ставить `blocked`

- Нет доступа к docker / сервис не поднимается — `blocked` с `blocking_reason` и шагами восстановления («поднять `docker compose up -d`», «проверить порт 5432»), а не «всё ок».
