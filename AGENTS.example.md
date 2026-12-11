<!--
KIT NOTE. This is AGENTS.example.md — a template. In your repo:
  1. Run `php artisan boost:install` (Laravel Boost) — it generates AGENTS.md with the foundation rules for YOUR package versions.
  2. Merge the sections "Docker Compose", "Skills Activation" and "Design concept (UI)" below into that AGENTS.md
     (drop the Design concept section if you have no design system).
  3. Replace <app-container> / <node-container> / `src` with values from project-profile.yaml.
  The package versions listed under "Foundational Context" are an example only.
-->
=== foundation rules ===

# Laravel Boost Guidelines

The Laravel Boost guidelines are specifically curated by Laravel maintainers for this application. These guidelines should be followed closely to ensure the best experience when building Laravel applications.

## Foundational Context

This application is a Laravel application and its main Laravel ecosystems package & versions are below. You are an expert with them all. Ensure you abide by these specific packages & versions.

- php - 8.4
- laravel/fortify (FORTIFY) - v1
- laravel/framework (LARAVEL) - v13
- laravel/prompts (PROMPTS) - v0
- laravel/boost (BOOST) - v2
- laravel/mcp (MCP) - v0
- laravel/pail (PAIL) - v1
- laravel/pint (PINT) - v1
- phpunit/phpunit (PHPUNIT) - v12
- tailwindcss (TAILWINDCSS) - v4

## Docker Compose

Laravel и PHP CLI выполняются в сервисе `**app**` (контейнер `<app-container>` (`compose.app_container` из `project-profile.yaml`) в `docker-compose.yml` в корне репозитория). Код: на хосте `./src` → в контейнере `/var/www/laravel`. Команды ниже запускать **из корня репозитория** (рядом с `docker-compose.yml`), когда стек поднят (`docker compose up -d` и т.п.).

Node/npm для фронтенда — сервис **`node`**, контейнер **`<node-container>`**. Поднимайте его в стеке (`docker compose up -d node` или полный `up -d`); затем предпочитайте **`docker compose exec node npm run …`** (build, dev, lint). Разовый контейнер `docker compose run --rm node …` допустим, но не заменяет требование, чтобы **`<node-container>` был Up** для сдачи фронтенда и аудита (см. `.cursor/skills/docker-compose-runtime-preflight/SKILL.md`).

| Задача                                                | Пример команды                                                                           |
| ----------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Artisan                                               | `docker compose exec app php artisan …`                                                  |
| Pint                                                  | `docker compose exec app vendor/bin/pint --dirty --format agent`                         |
| PHPUnit                                               | `docker compose exec app php artisan test --compact …`                                   |
| Tinker (одна команда)                                 | `docker compose exec app php artisan tinker --execute '…'`                               |
| Composer (разовый контейнер, entrypoint — `composer`) | `docker compose run --rm composer …` (например `composer install`, `composer require …`) |
| npm / Vite (в стеке, `<node-container>` Up)                   | `docker compose exec node npm run dev` или `docker compose exec node npm run build`      |


Если сервис `app` не запущен, `exec` недоступен: поднимите контейнеры или используйте `docker compose run --rm app php artisan …` там, где образ это позволяет. Если **`<node-container>`** не в статусе Up, выполните `docker compose up -d node` и проверьте `docker compose exec node node -v`.

Агент и окружение без локального PHP не должны вызывать голый `php` / `vendor/bin/pint` на хосте — используйте приведённые `docker compose` команды.

**Глобальные правила Cursor:** в домашнем каталоге добавлен файл `~/.cursor/rules/laravel-docker-compose-user.mdc` (если ваша версия Cursor подхватывает правила из `~/.cursor/rules/`). Иначе вставьте в *Cursor Settings → Rules* текст из секции «Для User Rules» в `.cursor/rules/laravel-docker-compose.mdc` в этом репозитории.

## Skills Activation

This project has domain-specific skills available. You MUST activate the relevant skill whenever you work in that domain—don't wait until you're stuck.

- `laravel-best-practices` — Apply this skill whenever writing, reviewing, or refactoring Laravel PHP code. This includes creating or modifying controllers, models, migrations, form requests, policies, jobs, scheduled commands, service classes, and Eloquent queries. Triggers for N+1 and query performance issues, caching strategies, authorization and security patterns, validation, error handling, queue and job configuration, route definitions, and architectural decisions. Also use for Laravel code reviews and refactoring existing Laravel code to follow best practices. Covers any task involving Laravel backend PHP code patterns. When adding, renaming, or removing HTTP routes, sync `api/bruno/` (`.bru` + `README.md`, `rules/bruno-sync.md`); `backend-auditor` checks that handles exist in both.
- `tailwindcss-development` — Always invoke when the user's message includes 'tailwind' in any form. Also invoke for: building responsive grid layouts (multi-column card grids, product grids), flex/grid page structures (dashboards with sidebars, fixed topbars, mobile-toggle navs), styling UI components (cards, tables, navbars, pricing sections, forms, inputs, badges), adding dark mode variants, fixing spacing or typography, and Tailwind v3/v4 work. The core use case: writing or fixing Tailwind utility classes in HTML templates (Blade, JSX, Vue). Skip for backend PHP logic, database queries, API routes, JavaScript with no HTML/CSS component, CSS file audits, build tool configuration, and vanilla CSS.
- `fortify-development` — ACTIVATE when the user works on authentication in Laravel. This includes login, registration, password reset, email verification, two-factor authentication (2FA/TOTP/QR codes/recovery codes), profile updates, password confirmation, or any auth-related routes and controllers. Activate when the user mentions Fortify, auth, authentication, login, register, signup, forgot password, verify email, 2FA, or references app/Actions/Fortify/, CreateNewUser, UpdateUserProfileInformation, FortifyServiceProvider, config/fortify.php, or auth guards. Fortify is the frontend-agnostic authentication backend for Laravel that registers all auth routes and controllers. Also activate when building SPA or headless authentication, customizing login redirects, overriding response contracts like LoginResponse, or configuring login throttling. Do NOT activate for Laravel Passport (OAuth2 API tokens), Socialite (OAuth social login), or non-auth Laravel features.
- `vps-ci-cd-delivery` — ACTIVATE for VPS bootstrap, server-side deploy (`scripts/deploy/deploy.sh`), `setup-server.sh`, Portainer, UFW/Fail2ban on the server, and GitHub Deploy Key for `git pull`. Covers the single-IP model where test and staging share one VPS (one active Compose profile at a time). **Local first:** after editing deploy scripts, run `bash scripts/deploy/preflight-local-deploy.sh` on the current environment (rule `.cursor/rules/deploy-local-first.mdc`) before VPS. Not for local `docker compose up` (use `docker-compose-runtime-preflight`).
- `vps-deploy-integration-gate` — ACTIVATE after every VPS deploy or bootstrap before marking CI/CD or infra work done. Mandatory remote health checks (curl, `docker compose ps`, Laravel sanity) on test or staging profile. Fail closed if GitHub Actions is green but the site is down.
- `infrastructure-compose-delivery` — ACTIVATE when editing Docker Compose, nginx, PHP Dockerfile, or compose profiles (default/test/staging). Pair with `docker-compose-runtime-preflight` after changes. Not for `.github/workflows/` (use `ci-workflow-delivery`).
- `ci-workflow-delivery` — ACTIVATE when editing `.github/workflows/`, CI validators under `scripts/ci/`, or adding blocking CI jobs. Pair with `application-security-gate` for supply-chain gates.
- `application-security-gate` — ACTIVATE for backend/QA work on routes, auth, policies, uploads, dependencies; also for infrastructure CI scope (SEC-02, SEC-05).
- `requirements-architecture-management` — ACTIVATE for SA work: inbox → `docs/epic/<epic>/traceability/` (UC, BR, matrix). See `docs/process/traceability.md`.
- `qa-testing-workflow` — ACTIVATE for QA planning and TestOps; docs-first before impl PRs.
- `design-system-delivery` — ACTIVATE for design-planner/generator: regions, states, tokens, responsive, interactions in no-figma or Figma specs.
- `design-screen-recipe` — ACTIVATE when planning or implementing UI composition; P0 regions need RECIPE-ID + KIT-ID + `Ui*` (not concept § citation alone).
- `frontend-designer-entry` — ACTIVATE for on-demand «нужен экран»: produce a screen-recipe and hand off to design-planner (default) or frontend-generator after design-auditor.
- `design-live-consistency` — ACTIVATE for frontend-auditor (and generator self-check) V-LIVE vs recipe/kit.
- `epic-recognition`, `intake-bootstrap` — ACTIVATE for intake: decide existing/new epic against `docs/epic/INDEX.md`, validate the profile, pick the lane.
- `requirements-discovery-pack` — ACTIVATE for requirements before architecture: write `docs/epic/<epic>/CONTEXT.md` (sources, integrations, constraints, assumptions).
- `architecture-threat-boundaries`, `architecture-nfr-profile` — ACTIVATE for architecture: trust zones/data classification and measurable NFR targets before options are chosen.
- `implementation-contract-safety`, `change-integration` — ACTIVATE for backend/frontend work: implement only approved contracts; isolated, published change line before auditor handoff.
- `platform-security-baseline` — ACTIVATE for infrastructure/CI/staging: secrets, environment isolation, reproducible provisioning.
- `skill-factory` — ACTIVATE when creating/patching Cursor skills or agents, or running a post-cycle skill retro. Search allowlisted sources **only when adopting an external** skill (record URL+license). Never writes `src/`.
- `design-spec-quality-gate` — ACTIVATE for design-auditor and design planning; spec-level DC-AUD before contracts/frontend.
- `vue-frontend-delivery` — ACTIVATE for frontend-planner/generator/auditor; mirror backend delivery from design-spec + contracts + approved frontend-plan.
- `vue-component-architecture` — ACTIVATE when creating or refactoring Vue pages, components, composables.
- `vue-testing-and-smoke-gate` — ACTIVATE before finalizing frontend tasks; route smoke + state verification. If the project has admin-managed public copy (CMS/settings): filled admin fields must paint on the public page (parity test + smoke); Inertia props alone do not count.
- `frontend-docker-integration-gate` — ACTIVATE as mandatory final gate for Vue/Inertia changes in Docker Compose.
- `vue-inertia-contract-safety` — ACTIVATE when frontend consumes Inertia props, routes, or API shapes.
- `frontend-contract-regression` — ACTIVATE when frontend touches props/contracts/state handling.
- `design-concept-compliance` — ACTIVATE for any UI in `src/resources/js/**`, Filament, or design spec work. Start at `docs/platform/design-system/READ_INDEX.md`. Citation budget: recipe + kit + one §.
- `design-consistency-audit` — ACTIVATE for design-auditor; 35-point checklist vs recipe rows (not collapsed V-01…V-10). Pair with `ux-heuristic-audit` (kit match ≠ task UX).
- `ux-heuristic-audit` — ACTIVATE for design-auditor, visual-qa-reviewer, and frontend-designer-coder self-score. UX-H (Nielsen) + UX-CR (crooked chrome: two primaries, mixed button heights, same look ≠ same behavior). Any applicable `0` or missing tables on new UI runs → reject. Not a CI gate. Skip Filament unless PO asks.
- `visual-qa-gate` — ACTIVATE after frontend-auditor for screenshot verdicts; **required** on `standard`/`critical` UI before qa-auditor. Fill UX-H + UX-CR on `visual-verdict.md`.
- `mockup-element-sverka` — ACTIVATE for visual-qa-reviewer (and frontend-auditor self-check) when the increment has `mockups/<version>` (or later). Inventory every labeled mock element vs live; fold-similarity is a reject. Icons, download filenames, thead type, extra live headings. **Generation match:** live icon/illustration version = mock pack version; leftover previous generation = miss; chrome fix toward the mock.
- `vue-ui-decomposition` — ACTIVATE when refactoring monolithic Vue pages (large profile/settings pages, etc.).
- `vue-ux-states-checklist` — ACTIVATE in frontend-planner; mandatory states per screen.
- `vue-a11y-patterns` — ACTIVATE for modals, polling status, form a11y.
- `vue-list-performance` — ACTIVATE for long search/import lists.

## Conventions

- You must follow all existing code conventions used in this application. When creating or editing a file, check sibling files for the correct structure, approach, and naming.
- Use descriptive names for variables and methods. For example, `isRegisteredForDiscounts`, not `discount()`.
- Check for existing components to reuse before writing a new one.

## Design concept (UI)

Start: `docs/platform/design-system/READ_INDEX.md`

Visual/UX SSOT: `docs/epic/shared/ux-ui/design-concept.md` (triad). Surface catalog: `docs/platform/design-system/concept/design-concept.md`  
Recipes: `docs/platform/design-system/recipes/`. Handbook: `docs/platform/design-system/concept/design-concept-handbook.md`

Applies to **Vue/Inertia** (`src/resources/js/**`) and **Filament admin** (`app/Filament/**`, `AdminPanelProvider`). Before UI PRs: citation budget (RECIPE-ID + KIT-ID + one §); auditors use handbook §7 (DC-AUD-*) and V-LIVE. Skill: `.cursor/skills/design-concept-compliance/SKILL.md`.

- Do not create verification scripts or tinker when tests cover that functionality and prove they work. Unit and feature tests are more important.

## Application Structure & Architecture

- Stick to existing directory structure; don't create new base folders without approval.
- Do not change the application's dependencies without approval.

## Frontend Bundling

- If the user doesn't see a frontend change reflected in the UI, it could mean they need to run `npm run build`, `npm run dev`, or `composer run dev`. Ask them.
- В Docker для Vite/npm из корня репозитория: `docker compose run --rm node npm run dev` или `npm run build` (сервис `node`, `working_dir` — `/var/www/laravel`).

## Documentation Files

- You must only create documentation files if explicitly requested by the user.

### Feature pipeline (SDLC kit)

- **Process config:** `docs/process/config.yaml` (lanes, stages, gates)
- **Process docs:** `docs/process/` — `pipeline.md`, `rules.md`, `glossary.md`, `context-map.md`
- **Epic artifacts** under `docs/epic/<epic>/` only
- **Work-plan templates:** `docs/templates/<domain>-<role>/`
- **Triad agents:** `.cursor/agents/<domain>-<role>.md`
- **On-demand:** `.cursor/agents/skill-factory.md`, `frontend-designer-coder.md`, `visual-qa-reviewer.md`

## Replies

- Be concise in your explanations - focus on what's important rather than explaining obvious details.

=== boost rules ===

# Laravel Boost

## Tools

- Laravel Boost is an MCP server with tools designed specifically for this application. Prefer Boost tools over manual alternatives like shell commands or file reads.
- Use `database-query` to run read-only queries against the database instead of writing raw SQL in tinker.
- Use `database-schema` to inspect table structure before writing migrations or models.
- Use `get-absolute-url` to resolve the correct scheme, domain, and port for project URLs. Always use this before sharing a URL with the user.
- Use `browser-logs` to read browser logs, errors, and exceptions. Only recent logs are useful, ignore old entries.

## Searching Documentation (IMPORTANT)

- Always use `search-docs` before making code changes. Do not skip this step. It returns version-specific docs based on installed packages automatically.
- Pass a `packages` array to scope results when you know which packages are relevant.
- Use multiple broad, topic-based queries: `['rate limiting', 'routing rate limiting', 'routing']`. Expect the most relevant results first.
- Do not add package names to queries because package info is already shared. Use `test resource table`, not `filament 4 test resource table`.

### Search Syntax

1. Use words for auto-stemmed AND logic: `rate limit` matches both "rate" AND "limit".
2. Use `"quoted phrases"` for exact position matching: `"infinite scroll"` requires adjacent words in order.
3. Combine words and phrases for mixed queries: `middleware "rate limit"`.
4. Use multiple queries for OR logic: `queries=["authentication", "middleware"]`.

## Artisan

- Run Artisan via the command line. В этом репозитории предпочтительно: `docker compose exec app php artisan …` из корня репозитория (см. **Docker Compose**). Если PHP доступен локально в `src/`, можно `php artisan` из каталога `src`.
- Use `php artisan list` to discover available commands and `php artisan [command] --help` to check parameters.
- Inspect routes with `php artisan route:list`. Filter with: `--method=GET`, `--name=users`, `--path=api`, `--except-vendor`, `--only-vendor`.
- Read configuration values using dot notation: `php artisan config:show app.name`, `php artisan config:show database.default`. Or read config files directly from the `config/` directory.
- To check environment variables, read the `.env` file directly.

## Tinker

- Execute PHP in app context for debugging and testing code. Do not create models without user approval, prefer tests with factories instead. Prefer existing Artisan commands over custom tinker code.
- В Docker: `docker compose exec app php artisan tinker --execute 'Your::code();'` (из корня репозитория).
- Always use single quotes to prevent shell expansion (на хосте): `php artisan tinker --execute 'Your::code();'`
  - Double quotes for PHP strings inside: `php artisan tinker --execute 'User::where("active", true)->count();'`

=== php rules ===

# PHP

- Always use curly braces for control structures, even for single-line bodies.
- Use PHP 8 constructor property promotion: `public function __construct(public GitHub $github) { }`. Do not leave empty zero-parameter `__construct()` methods unless the constructor is private.
- Use explicit return type declarations and type hints for all method parameters: `function isAccessible(User $user, ?string $path = null): bool`
- Use TitleCase for Enum keys: `FavoritePerson`, `BestLake`, `Monthly`.
- Prefer PHPDoc blocks over inline comments. Only add inline comments for exceptionally complex logic.
- Use array shape type definitions in PHPDoc blocks.

=== laravel/core rules ===

# Do Things the Laravel Way

- Use `php artisan make:` commands to create new files (i.e. migrations, controllers, models, etc.). You can list available Artisan commands using `php artisan list` and check their parameters with `php artisan [command] --help`.
- If you're creating a generic PHP class, use `php artisan make:class`.
- Pass `--no-interaction` to all Artisan commands to ensure they work without user input. You should also pass the correct `--options` to ensure correct behavior.

### Model Creation

- When creating new models, create useful factories and seeders for them too. Ask the user if they need any other things, using `php artisan make:model --help` to check the available options.

## APIs & Eloquent Resources

- For APIs, default to using Eloquent API Resources and API versioning unless existing API routes do not, then you should follow existing application convention.

## URL Generation

- When generating links to other pages, prefer named routes and the `route()` function.

## Testing

- When creating models for tests, use the factories for the models. Check if the factory has custom states that can be used before manually setting up the model.
- Faker: Use methods such as `$this->faker->word()` or `fake()->randomDigit()`. Follow existing conventions whether to use `$this->faker` or `fake()`.
- When creating tests, make use of `php artisan make:test [options] {name}` to create a feature test, and pass `--unit` to create a unit test. Most tests should be feature tests.

## Vite Error

- If you receive an "Illuminate\Foundation\ViteException: Unable to locate file in Vite manifest" error, you can run `npm run build` or ask the user to run `npm run dev` or `composer run dev`.

=== pint/core rules ===

# Laravel Pint Code Formatter

- If you have modified any PHP files, you must run Pint before finalizing changes. В Docker: `docker compose exec app vendor/bin/pint --dirty --format agent` из корня репозитория (см. **Docker Compose**). Локально из `src/`: `vendor/bin/pint --dirty --format agent`.
- Do not run `vendor/bin/pint --test --format agent`, simply run `vendor/bin/pint --format agent` to fix any formatting issues.

=== phpunit/core rules ===

# PHPUnit

- This application uses PHPUnit for testing. All tests must be written as PHPUnit classes. Use `php artisan make:test --phpunit {name}` to create a new test.
- If you see a test using "Pest", convert it to PHPUnit.
- Every time a test has been updated, run that singular test.
- When the tests relating to your feature are passing, ask the user if they would like to also run the entire test suite to make sure everything is still passing.
- Tests should cover all happy paths, failure paths, and edge cases.
- You must not remove any tests or test files from the tests directory without approval. These are not temporary or helper files; these are core to the application.

## Running Tests

- Run the minimal number of tests, using an appropriate filter, before finalizing.
- В Docker из корня репозитория: `docker compose exec app php artisan test --compact …` (те же аргументы, что ниже).
- To run all tests: `php artisan test --compact`.
- To run all tests in a file: `php artisan test --compact tests/Feature/ExampleTest.php`.
- To filter on a particular test name: `php artisan test --compact --filter=testName` (recommended after making a change to a related file).
