# API-контракты — Scramble + oasdiff

**Инструменты:** `dedoc/scramble` 0.13.x (OpenAPI из маршрутов, FormRequest, API Resources) и `oasdiff` (action `oasdiff/oasdiff-action/breaking` v0.2.5, закреплён по SHA). 0 LLM-токенов.

| Что | Где | Когда срабатывает |
| --- | --- | --- |
| Конфиг | `templates/laravel-app/config/scramble.php` → `<app_dir>/config/scramble.php` | — |
| Экспорт | `composer api:export` → `api/openapi.json` (коммитится) | вручную, после изменения `routes/api.php` |
| Дрейф кода и спеки | `reusable-php-quality.yml`, шаг «OpenAPI drift» (input `openapi_spec`, по умолчанию `api/openapi.json`) | файл есть **и** `dedoc/scramble` в `composer.json` |
| Breaking changes | `ci.yml`, job `api-contracts` | только PR; спека есть и в базе, и в голове PR |

**Проекты без API:** нет `api/openapi.json` — оба шага зелёные no-op с `::notice::`. Первый PR со спекой проходит без oasdiff (сравнивать не с чем).

**Breaking change намеренный:** поднять `info.version` (major) в `config/scramble.php`, описать миграцию клиентов в `docs/modules/<module>/decisions.md`; при необходимости исключения — `.oasdiff.yaml` / `err-ignore` с комментарием и согласием PO. Отключать job нельзя.

**Роли:** `architect` описывает контракт в `docs/modules/<module>/contracts/`; `backend-dev` реализует и коммитит экспорт; `spec-gate` сверяет контракт, `code-gate` — что CI-проверки зелёные. Docs UI Scramble (`/docs/api`) — только вне production (`RestrictedDocsAccess`).
