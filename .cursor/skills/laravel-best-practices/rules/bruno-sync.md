# Bruno collection sync

Canonical poke collection: **`api/bruno/`** at the repository root.

This is the living HTTP request set for developers and auditors. It is not a contract SSOT (contracts stay in `docs/modules/<module>/contracts/`) and not a test suite (PHPUnit stays in `src/tests/`).

Two artifacts must stay in lockstep:

| Artifact | Role |
| --- | --- |
| `api/bruno/**/*.bru` | Runnable request (method + path + body) |
| `api/bruno/README.md` | Human inventory of every handle (method, path, route, auth, notes) |

## Planner (always)

`backend-planner` writes a **Bruno** section in every plan (`docs/modules/<module>/increments/<NNN>/brief.md`, template `docs/templates/module/increments/001/brief.md`):

- Handles in scope → table of method / path / route / auth / `.bru` action / README action.
- No HTTP handles → one explicit `n/a` row.

Omitting the section is a planning defect. Generator then executes that table; auditor checks the result.

## When you add or change a route

If the change introduces, renames, or removes an **app-owned HTTP handle**, update **both** in the **same** backend change:

1. Add, rename, or delete a `.bru` request whose URL path and method match the Laravel route.
2. Set `docs { route: <name> }` to the **registered** Laravel name (`php artisan route:list` / Fortify registration). Do not invent names.
3. Unnamed handles (today: `GET /up`): set `docs.route` **and** the README Route column to the token `none`. Auditors match these on **method + path**, not on a made-up name.
4. Add, rename, or delete the matching row in `api/bruno/README.md` (same method, path, route token, auth, short note).
5. Keep folders by domain (`02-public`, `03-auth`, `04-account`, `05-api`, `06-admin`, …). Create a new folder only for a new domain.
6. Use `{{baseUrl}}` and environment vars — never hardcode hosts or commit passwords.
7. Mutating requests must work after `00-session/bootstrap` (CSRF via `{{csrf}}` / `X-XSRF-TOKEN`).

A `.bru` without a README row (or a README row without a `.bru`) is incomplete.

## What must be in Bruno + README

| Include | Exclude |
| --- | --- |
| Routes in `src/routes/web.php`, `src/routes/api.php` and any other app-owned route files | `src/routes/console.php` |
| Laravel health `GET /up` (unnamed; Route token `none`) | Framework internals |
| Fortify routes for **enabled** features (`config/fortify.php`); names = registered Laravel names | Disabled Fortify features |
| Admin panel (Filament) **GET login / POST logout / GET dashboard** only | Admin-panel Livewire internals (`/admin/*/...`), including login **submit** (not `POST /admin/login`) |

Do not write `src/routes/*.php` as a trigger — that glob includes `console.php`.

Guest and auth variants of the same path are one request. Document auth in README and in `docs` if it matters.

## What not to do

- Do not put collections under `docs/modules/<module>/` — epics archive and the poke set would fragment.
- Do not put collections under `src/` — Bruno is not Laravel application code.
- Do not skip Bruno or the README because PHPUnit already covers the route. Tests prove behavior; Bruno + README are how humans find and poke the handle.
- Do not invent paths that are not registered in Laravel.

## Auditor pairing

`backend-auditor` fail-closes when the backend diff adds or changes an include-list handle and `api/bruno/` is missing the `.bru` **or** the README row.

Match rule:

- Named handle: `docs.route` + README Route = Laravel name, plus method + path.
- Unnamed handle: `docs.route` + README Route = `none`, plus method + path.

See `docs/process/rules.md` (Bruno gate).
