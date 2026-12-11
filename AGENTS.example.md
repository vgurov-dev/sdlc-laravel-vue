<!--
KIT NOTE. Template, ~6 KB on purpose: AGENTS.md is paid in EVERY request (docs/kit/token-baseline.md).
  1. `php artisan boost:install` generates AGENTS.md with Boost foundation rules for YOUR versions.
  2. Merge the kit sections below ("Docker Compose", "Skills", "Pipeline", "Design concept") into it; drop Design if no design system.
  3. Replace <app-container> / <node-container> / `src` with project-profile.yaml values.
  Do NOT paste skill descriptions here — the skill catalog already carries them (that duplication cost ~2.5k tokens/request).
-->
=== foundation rules ===

# Laravel Boost Guidelines

Laravel app; follow these package versions exactly (example): php 8.4 · laravel/framework v13 · fortify v1 · prompts v0 · boost v2 · mcp v0 · pail v1 · pint v1 · phpunit v12 · tailwindcss v4.

## Docker Compose

PHP/Laravel run in service `app` (`<app-container>`), host `./src` → `/var/www/laravel`; Node in service `node` (`<node-container>`, must be Up for frontend delivery/audit). Run from repo root with the stack up. No bare `php`/`vendor/bin/*` on the host.

| Task | Command |
|---|---|
| Artisan | `docker compose exec app php artisan …` |
| Pint | `docker compose exec app vendor/bin/pint --dirty --format agent` |
| Tests | `docker compose exec app php artisan test --compact [--filter=…]` |
| Tinker | `docker compose exec app php artisan tinker --execute '…'` |
| Composer | `docker compose run --rm composer …` |
| Vite | `docker compose exec node npm run dev` / `npm run build` |

`app` down → `docker compose up -d` (or `run --rm app …`); node down → `docker compose up -d node`. Preflight: `.cursor/skills/docker-compose-runtime-preflight/SKILL.md`.

## Skills

Activate the matching skill from the catalog BEFORE working in its domain (Laravel PHP → `laravel-best-practices`; Tailwind → `tailwindcss-development`; Vue/Inertia → `vue-*`; migrations → `backend-db-safety-gate`; Redis/queues → `redis-queues-and-cache`; Filament/Livewire → `filament-livewire-patterns`; tests → `qa-automated-tests`). Route changes: sync `api/bruno/` (`.bru` + README).

## Conventions

- Follow sibling files for structure and naming; descriptive names (`isRegisteredForDiscounts`); reuse existing components.
- No new base folders or dependency changes without approval. No docs unless asked (docflow v2 artifacts are not "extra docs").
- Prefer tests over verification scripts/tinker.
- Frontend change not visible → `npm run build` / `npm run dev`.
- Replies: concise.

## Pipeline (SDLC kit)

- Config `docs/process/config.yaml`; process `docs/process/{pipeline,rules,audit-gates,docflow}.md`.
- Source of truth per module: `docs/modules/<module>/spec.yaml`; increments `increments/<NNN>/{brief.md,delta.yaml,verdicts.yaml}`. Code `#[Implements('ID')]`, tests `#[Covers('ID')]`; README is generated (`scripts/ci/generate-module-docs.py`).
- Agents `.cursor/agents/<role>.md` (13: authors, gates, orchestrator); model tiers `docs/process/model-routing.yaml`; next step `python3 .cursor/scripts/next-wave.py`.
- Agents/CI touch dev/stand only — never prod.

## Design concept (UI)

Start `docs/platform/design-system/READ_INDEX.md`; SSOT `docs/modules/shared/ux-ui/design-concept.md`; recipes `docs/platform/design-system/recipes/`. Applies to Vue/Inertia and Filament. UI PR: cite RECIPE-ID + KIT-ID; gates use handbook §7 + `ui-probes`. Rule `.cursor/rules/design-concept-compliance.mdc`.

=== boost rules ===

# Laravel Boost

- Prefer Boost MCP tools: `search-docs` (ALWAYS before code changes; broad topic queries, no package names; `"quoted"` = exact phrase, several queries = OR), `database-schema` (before migrations/models), `database-query` (read-only), `get-absolute-url` (before sharing URLs), `browser-logs` (recent only).
- Artisan: `php artisan list`, `[command] --help`, `route:list --path=api`, `config:show app.name`; env → read `.env`.
- Tinker only for debugging; single quotes outside, double inside. Don't create models without approval.

=== php rules ===

# PHP

- Curly braces always; constructor promotion; no empty `__construct()`; explicit param/return types; TitleCase enum keys; PHPDoc (array shapes) over inline comments.

=== laravel/core rules ===

# Laravel way

- Use `php artisan make:*` (`make:class` for plain classes) with `--no-interaction`. New model → factory + seeder.
- APIs: Eloquent API Resources + versioning unless the app does otherwise. Links: named routes + `route()`.
- Tests: factories (check states), `fake()`/`$this->faker` per convention, mostly feature tests (`make:test [--unit]`).
- ViteException "Unable to locate file in Vite manifest" → `npm run build` or ask to run `npm run dev`.

=== pint/core rules ===

- Modified PHP → run Pint (`vendor/bin/pint --dirty --format agent`, Docker form above) before finishing; don't use `--test`.

=== phpunit/core rules ===

- PHPUnit classes only (convert Pest); `php artisan make:test --phpunit {name}`.
- After each test change run that test (`--filter`); then offer the full suite. Cover happy, failure and edge paths. Never delete tests without approval.
