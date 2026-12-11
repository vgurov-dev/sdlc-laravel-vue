# Шаблон: план инфраструктуры (роль `infrastructure-planner`)

Черновик для `docs/epic/<epic>/plans/infrastructure-planner/plan-infrastructure.md`.  
Процесс: `docs/process/infrastructure-triad.md`.

## Метаданные

| Поле | Значение |
|------|----------|
| Эпик | `<epic>` |
| Тип | feature scope / platform epic |
| Дата | |

## Scope

| В scope | Out of scope |
|---------|--------------|
| | |

## Profiles

| Profile | Файлы compose | Зачем в этом эпике |
|---------|---------------|-------------------|
| local default | `docker-compose.yml` | |
| test | + `docker-compose.test.yml` | |
| staging | + `docker-compose.staging.yml` | |

## Remote (VPS)

| | |
| --- | --- |
| Remote in scope? | yes / no |
| Target profile | test / staging |
| Secrets touched? | TEST_* / STAGING_* / none |

## Paths (ownership)

Список файлов/директорий из плана изменений:

- `docker-compose*.yml`
- `docker/nginx/`
- `.github/workflows/`
- `scripts/deploy/`
- `docs/platform/specs/`

## Риски и rollback

| Risk | Mitigation | Rollback |
|------|------------|----------|
| | | |

## Prerequisites

- [ ] `architecture-auditor` → `approved` (если новый сервис)
- [ ] `contracts-auditor` → `approved` (если infra в feature epic после contracts)

## Evidence ожидания (generator → auditor)

| ID | Artifact |
|----|----------|
| INF-01 | `docker compose config` output |
| INF-02 | `docker compose ps` |
| INF-03 | CI check names |
| INF-06 | deploy log / curl (if remote) |

## Согласование

**Статус:** черновик / согласовано (дата).
