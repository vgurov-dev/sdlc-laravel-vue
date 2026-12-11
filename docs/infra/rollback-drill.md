# Учения по откату (rollback drill)

Цель: убедиться, что стенд `stand-<id>` откатывается на предыдущий релиз за минуты и это проверено руками, а не «на бумаге». Только dev-сервер, никогда прод.

## Как устроен откат

- `infra/ansible/roles/ephemeral-stand` кладёт каждый деплой в `/srv/stands/stand-<id>/releases/<epoch>/`, симлинк `current` → новый релиз, `previous` → прошлый (хранится `stand_keep_releases`, по умолчанию 2).
- `infra/ansible/playbooks/rollback-stand.yml` меняет местами `current`/`previous`, делает `docker compose up -d --build --wait` и ждёт `GET /up` = 200.
- БД стенда не откатывается (стенд эфемерный, данные из `StressFixturesSeeder`). Миграции для прод-релизов должны быть обратносовместимыми (expand → contract) — это проверяет backend-auditor.

## Запуск

На dev-сервере (или job на раннере `[self-hosted, stand]` через `workflow_dispatch`), из корня репозитория:

```bash
scripts/ops/rollback-drill.sh            # stand_id = drill-<дата>
KEEP_STAND=1 scripts/ops/rollback-drill.sh drill-manual   # оставить стенд для разбора
```

Скрипт: деплой N → деплой N+1 → откат на N → healthcheck → teardown (`trap EXIT`). В конце печатает длительности.

## Критерии успеха

| Проверка | Порог |
| --- | --- |
| Откат включая healthcheck | ≤ 5 минут |
| После отката `GET /up` = 200 | да |
| Teardown убрал контейнеры, тома, сеть `stand-<id>` | да (`docker ps -a --filter label=com.docker.compose.project=stand-<id>` пусто) |

## Периодичность

Раз в месяц и после любых изменений в `infra/ansible/roles/ephemeral-stand/`. Результат — строка в журнале ниже.

## Журнал

| Дата | Кто | stand_id | Деплой N, с | Откат, с | Итог | Заметки |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | первый прогон после подключения dev-сервера |
