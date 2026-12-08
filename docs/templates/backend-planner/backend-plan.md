# Шаблон: план backend (роль `backend-planner`)

Используй как основу для `docs/epic/<epic>/plans/backend-planner/backend-plan.md`.

Skills: `.cursor/skills/laravel-backend-delivery/SKILL.md`, `.cursor/skills/laravel-best-practices/rules/bruno-sync.md`.

Не удаляй блок **Bruno**. Если HTTP-ручек в скоупе нет — заполни `n/a`, не выкидывай секцию.

## Метаданные

| Поле | Значение |
|------|----------|
| Epic | `<epic>` |
| Feature | `<feature-name>` |
| Ветка Git | `feature/<feature-name>-<suffix>` |
| Дата | |

## Bruno (обязательный блок — всегда)

Канон: `api/bruno/` (`.bru` + `README.md`). Generator синкает в том же изменении, что и маршрут. Auditor: `BRUNO-01` / `BRUNO-02`.

| Include | Exclude |
| --- | --- |
| Routes in `src/routes/web.php`, `src/routes/api.php` and any other app-owned route files | `src/routes/console.php` |
| Laravel health `GET /up` (unnamed; Route token `none`) | Framework internals |
| Fortify routes for **enabled** features (`config/fortify.php`); names = registered Laravel names | Disabled Fortify features |
| Admin panel (Filament) **GET login / POST logout / GET dashboard** only | Admin-panel Livewire internals (`/admin/*/...`), including login **submit** (not `POST /admin/login`) |

Не пиши `src/routes/*.php` как триггер. Безымянные ручки: колонка Route = `none`.

| Method | Path | Route | Auth | Действие в `api/bruno/` | README row |
| --- | --- | --- | --- | --- | --- |
| GET | `/example` | `example.show` | guest | add / rename / delete / unchanged | add / rename / delete / unchanged |

Если ручек нет:

| Method | Path | Route | Auth | Действие в `api/bruno/` | README row |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | n/a — HTTP handles not in scope | n/a |

## In scope / out of scope

- …

## Planned file changes

| File | Action | Summary |
|------|--------|---------|
| | | |
