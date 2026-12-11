---
name: pre-commit-quality-gates
description: >-
  Guides use of pre-commit (and equivalents) so local commits and agent edits
  respect the same quality gates as CI. Requires activating matching project
  skills from .cursor/skills for the languages and domains touched. Use when
  configuring or running git hooks, pre-commit, lefthook, Husky, lint-staged,
  or when finishing changes that should pass formatters and linters. Activates
  when the user mentions pre-commit, precommit, git hooks, code format checks
  before commit, or aligning local checks with CI.
---

# Pre-commit and local quality gates

## Purpose

**pre-commit** is a framework for running checks before a commit (or on demand). Team equivalents include **Lefthook**, **Husky + lint-staged**, or **Composer/npm scripts** invoked manually or from CI.

The agent should treat **formatting and linting** as **language-specific**: backend and frontend each use the tools that match their stack, orchestrated by pre-commit or the repo’s chosen hook system.

## Mandatory pairing with other project skills

**Do not rely on this skill alone** for “is the change good?” — combine it with the **domain skills** under `.cursor/skills/` that match what was edited.

1. **Read** (at session start or before sign-off) the relevant `SKILL.md` file(s) from `.cursor/skills/<skill-name>/SKILL.md` using the table below.
2. **Apply** their rules while fixing hook failures or reviewing diffs — hooks catch syntax/style; skills catch architecture, security, and project conventions.

| If the change touches… | Load and follow |
|------------------------|-----------------|
| PHP/Laravel (controllers, models, requests, routes, jobs, etc.) | `laravel-best-practices` |
| Authentication / Fortify / 2FA / profile (PHP or related UI) | `fortify-development` |
| Tailwind classes in Vue/Blade/JSX templates, layout/styling work | `tailwindcss-development` |
| QA planning, test docs in `docs/modules/<module>/increments/<NNN>/brief.md`, tester questions in spec.yaml | `qa-workflow` |
| Product requirements structure, `docs/modules/<module>/` workflows | `requirements-architecture-management` |
| Laravel feature delivery from `docs/modules/<module>/increments/<NNN>/brief.md`, `docs/modules/<module>/contracts/`, `docs/modules/<module>/increments/<NNN>/brief.md` + spec.yaml | `laravel-backend-delivery` |

If multiple rows apply, load **all** matching skills before declaring work complete.

## Language responsibilities

| Layer | Role | Typical tools (follow what the repo already uses) |
|-------|------|---------------------------------------------------|
| **Backend (PHP / Laravel)** | Code style and static checks for PHP | **Laravel Pint** for formatting; **PHPStan** or **Psalm** if the project adds them; PHPUnit/Pest for tests |
| **Frontend (JS / TS / Vue / etc.)** | Code style and lint for scripts and components | **ESLint** for lint rules; **Prettier** (or ESLint stylistic rules) for consistent formatting; **Stylelint** if CSS is linted separately |

Do **not** assume one tool formats everything: PHP and JavaScript/TypeScript need their respective pipelines. Pre-commit hooks should call the right command per file type (or delegate to `composer` / `npm` scripts that already encode the stack).

## Agent workflow

1. **Discover** what exists at the repo root: `.pre-commit-config.yaml` / `.yml`, `lefthook.yml`, `.husky/`, `lint-staged` in `package.json`, `Makefile`, `composer.json` scripts (`pint`, `phpstan`, `test`, …), `package.json` scripts (`lint`, `format`, `eslint`, …).
2. **Match the project**: reuse existing scripts and hook tools; do not introduce a second parallel system without explicit user approval (same rule as for new dependencies).
3. **Load domain skills** per the table in «Mandatory pairing» for the files you changed.
4. **Run checks** before treating backend or frontend work as done:
   - PHP changes: run **Pint** (and tests) per project docs — in this repository, prefer **Docker** from the repo root (`docker compose exec app …`), not bare `php` on the host if PHP is absent locally.
   - Frontend changes: run **npm** scripts the project defines (e.g. `lint`, `format:check`); use **Docker** for `node` when that is the project standard (`docker compose run --rm node npm run …`).
5. **If hooks fail**, fix the reported issues using both hook output **and** the loaded domain skills, or explain what must be installed (e.g. `pre-commit install`) so the user can run hooks locally.

## Clean code gate (mandatory for code changes)

Passing hooks is necessary but not sufficient. A task with green hooks can still be rejected if readability and maintainability are poor.

### Applicability formula

- **When to apply:** any change in production code (PHP, JS/TS/Vue, Blade, config affecting behavior).
- **Must:** keep functions focused, names domain-specific, branching simple, duplication reduced, magic values named.
- **Must not:** hide behavior behind vague names, ship large mixed-responsibility methods, leave "temporary" code without explicit agreement.
- **Done when:** hooks pass **and** self-check confirms clean code criteria.
- **If conflict:** follow project/domain skills first, then choose the smallest clean-code improvement that does not violate existing conventions.

### Acceptable / Unacceptable examples

- **Function scope**
  - Acceptable: controller delegates to action/service; one method handles one use-case.
  - Unacceptable: controller validates, queries, transforms, and dispatches side effects in one long method.
- **Naming**
  - Acceptable: `searchFilters`, `isEligibleForRetry`, `publishAttemptCount`.
  - Unacceptable: `data`, `tmp`, `doStuff`, `handleIt`.
- **Branching**
  - Acceptable: early return / guard clauses that flatten nested conditions.
  - Unacceptable: 4-level nested `if/else` with mixed concerns.
- **Duplication**
  - Acceptable: shared repeated logic extracted into existing helper/composable/service where it fits architecture.
  - Unacceptable: copy-paste same validation/transform block across files "for speed".
- **Comments**
  - Acceptable: comment explains business constraint or non-obvious tradeoff.
  - Unacceptable: comment repeats obvious line-by-line code behavior.

### Borderline cases to highlight explicitly

- **Small intentional duplication:** allowed only when extraction would worsen readability or create premature abstraction. Note the reason in PR/summary.
- **Legacy area inconsistency:** do not refactor whole module without request; apply Boy Scout Rule to touched lines and document remaining debt.
- **Performance vs readability tradeoff:** if optimized code is less readable, add a short rationale and measured impact.
- **Large method left partially cleaned:** acceptable only with explicit follow-up item; otherwise not done.
- **Framework convention vs generic clean-code advice:** framework/project convention wins (e.g., Laravel/Vue idioms), but still enforce naming and single responsibility within that idiom.

## Adding or changing hooks

- Treat new hook infrastructure like any **non-trivial dependency**: propose options, document the choice, and get **explicit approval** before adding files such as `.pre-commit-config.yaml` or changing CI to match.
- Prefer **thin hooks** that call existing `composer` / `npm` scripts so there is a single source of truth for commands.

## When this skill does not apply

- Pure documentation or requirements edits with no code.
- Tasks where the user explicitly forbids running formatters or hooks.
