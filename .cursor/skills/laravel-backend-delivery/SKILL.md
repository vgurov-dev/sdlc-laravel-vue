---
name: laravel-backend-delivery
description: Deliver Laravel backend features from agreed plans only. Use when implementing or planning PHP/Laravel code for a feature, when docs/modules/<module>/spec.yaml and docs/modules/<module>/increments/<NNN>/brief.md, docs/modules/<module>/contracts/, and docs/modules/<module>/increments/<NNN>/brief.md are in place per docs/process/pipeline.md. When routes change, sync api/bruno/ (.bru + README.md).
---

# Laravel Backend Delivery

## Role and responsibility

- Role: Laravel/PHP backend developer.
- Scope: backend only (PHP, Laravel, database access, tests).
- Primary quality goals: correctness, maintainability, and performance.

## Mandatory source of truth

- Write code **only** from **`docs/modules/<module>/spec.yaml`**, **`docs/modules/<module>/contracts/`** (contracts and data), **`docs/modules/<module>/increments/<NNN>/brief.md`** (approved test plan and cases), and the **agreed** **`docs/modules/<module>/increments/<NNN>/brief.md`** implementation plan.
- If required plan artifacts are missing or not user-approved, do not start implementation; list gaps and wait for alignment.

## Required workflow per feature

1. Identify `<feature-name>` from user input and read `docs/modules/<module>/spec.yaml`, `docs/modules/<module>/contracts/`, `docs/modules/<module>/increments/<NNN>/brief.md`, and existing `docs/modules/<module>/increments/<NNN>/brief.md`.
2. Create or refine the development plan at `docs/modules/<module>/increments/<NNN>/brief.md` (or adjacent naming agreed in the feature folder).
3. Build the plan **with the user** before coding:
   - implementation steps;
   - files to change/create;
   - risks and assumptions;
   - test strategy;
   - **Bruno section (always):** every plan at `docs/modules/<module>/increments/<NNN>/brief.md` must list HTTP handles to sync in `api/bruno/` (`.bru` + README row), or an explicit `n/a — HTTP handles not in scope`. Template: `docs/templates/module/increments/001/brief.md`. Do not drop the section.
4. If anything is unclear during planning, ask clarifying questions before coding.
5. Only after plan alignment with user, implement backend code.

## Laravel file creation policy (Docker Compose)

- Create Laravel components through Artisan in Docker Compose whenever architecture supports it:
  - `docker compose exec app php artisan make:controller ...`
  - `docker compose exec app php artisan make:request ...`
  - `docker compose exec app php artisan make:model ...`
  - `docker compose exec app php artisan make:test ...`
- Use direct file creation/editing only when Laravel architecture does not provide appropriate generator (for example, some custom service/action classes).

## Bruno collection sync

Canonical poke collection: **`api/bruno/`** at the repository root (not `src/`, not `docs/modules/<module>/`).

When backend work adds, renames, or removes an include-list HTTP handle, sync **both** in the same change.

| Include | Exclude |
| --- | --- |
| Routes in `src/routes/web.php`, `src/routes/api.php` and any other app-owned route files | `src/routes/console.php` |
| Laravel health `GET /up` (unnamed; Route token `none`) | Framework internals |
| Fortify routes for **enabled** features (`config/fortify.php`); names = registered Laravel names | Disabled Fortify features |
| Admin panel (Filament) **GET login / POST logout / GET dashboard** only | Admin-panel Livewire internals (`/admin/*/...`), including login **submit** (not `POST /admin/login`) |

Do not write `src/routes/*.php` as a trigger — that glob includes `console.php`.

1. Add, rename, or delete the matching `.bru` request.
2. Set `docs { route: <name> }` to the registered Laravel name (`route:list`). Unnamed handles: token `none` (match on method + path).
3. Add, rename, or delete the matching row in `api/bruno/README.md` (method, path, route token, auth, note).
4. Keep `{{baseUrl}}` and environment vars; do not commit passwords (`api/bruno/environments/*.local.bru` is gitignored).
5. Mutating requests must run after `00-session/bootstrap` (CSRF).

A `.bru` without a README row (or the reverse) is incomplete. Do not treat PHPUnit as a substitute.

Rule file: `.cursor/skills/laravel-best-practices/rules/bruno-sync.md`.  
Auditor: `backend-auditor` fail-closes if a new/changed include-list route has no `.bru` **or** no README row.

## Testing policy

- Unit/feature tests are required for implemented backend logic.
- Before writing tests, review:
  - `docs/modules/<module>/increments/<NNN>/brief.md`
  - `docs/modules/<module>/spec.yaml` and linked files
- Keep tests traceable to requirements and existing testing conventions.
- Prefer the smallest relevant test scope first, then expand as needed.

## Performance policy

- Default to performance-aware Laravel patterns:
  - avoid N+1 queries;
  - select only needed columns;
  - paginate/limit heavy listings;
  - use indexes-friendly filtering/sorting patterns;
  - cache only where justified by requirement/load.
- If performance trade-offs exist, document them in the plan.

## Change-risk and regression policy

- If implementation changes or breaks existing established logic, explicitly notify the user during planning.
- Mark that regression testing is required.
- List impacted flows and required regression checks before implementation.

## Communication style

- Explain what is being done in detail in `docs/modules/<module>/increments/<NNN>/brief.md`.
- Keep explanations concrete: what changed, why it is needed, expected impact.
- If uncertain, ask questions early instead of assuming.
