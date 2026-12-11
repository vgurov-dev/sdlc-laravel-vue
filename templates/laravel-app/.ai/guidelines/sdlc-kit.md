# SDLC kit rules (custom Boost guideline)

Copied into `<app_dir>/.ai/guidelines/` — Laravel Boost 2.x adds it to the generated `AGENTS.md`
on `php artisan boost:install` / `boost:update`. Keep it short: the kit rules live in `.cursor/`.

- Run PHP and Node only through `docker compose exec` (see `AGENTS.md` → Docker Compose).
- Agents and CI work on dev / stands only, never production.
- Architecture layers: `deptrac.yaml` (`composer arch:check`); Domain (`app/Models`, `app/Enums`, `app/Data`) does not depend on HTTP, Livewire / Filament or jobs.
- Static analysis: PHPStan 2 + Larastan 3, level 8 (`composer phpstan`); only shrink `phpstan-baseline.neon`.
- API: FormRequests + API Resources so Scramble can infer the schema; after changing `routes/api.php` run `composer api:export` and commit `api/openapi.json`.
- Traceability: `#[Implements('<REQ-ID>')]` on production code, `#[Covers('<REQ-ID>')]` on tests.
