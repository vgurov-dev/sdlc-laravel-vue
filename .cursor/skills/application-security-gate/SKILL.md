---
name: application-security-gate
description: Application security gate for Laravel backend and QA. Maps OWASP Top 10:2025 to the project stack (Laravel 13, Fortify, Inertia, policies). Mandates authorization negative tests, input validation, supply-chain checks, and auditor evidence.
---

# Application Security Gate

## When to activate

Activate for **any** backend or QA work that touches:

- HTTP routes, controllers, Form Requests, policies, gates
- Authentication, sessions, Fortify flows, 2FA
- File upload, import jobs, exports/feeds, search APIs
- User-owned or tenant-scoped data (profile, imports, user documents)
- Dependency changes (`composer.json`, `package.json`)

**Target roles:** `backend-generator`, `backend-auditor`, `qa-generator`, `qa-auditor`.

**Profile:** read `project-profile.yaml` — `stack.backend` (`none` → Laravel-specific rows n/a), `ci.blocking_jobs`, `ci.primary_workflow`. Missing profile → **blocked**.

Cross-reference: `.cursor/skills/laravel-best-practices/rules/security.md`, `qa-integration-testing-laravel`, `auditor-fail-closed`.

---

## OWASP Top 10:2025 → project checklist

Use this table in implementation, QA plans, and auditor notes. Every **mutating** endpoint must have a row in the **authz matrix** (see QA template).

| OWASP 2025 | Laravel / stack focus | Generator must | Auditor must verify |
| --- | --- | --- | --- |
| **A01 Broken Access Control** | Policies, `Gate::authorize`, route middleware, IDOR on `{importJob}`, `{document}`, profile routes | Authorize in Form Request or controller; scope queries to owner; never trust client-sent `user_id` | Negative tests: guest + wrong user → 403/404; no data leak in error payloads |
| **A02 Security Misconfiguration** | `APP_DEBUG`, CORS, `.env` exposure, default credentials, verbose errors in prod | Use env-driven config; no secrets in repo; `config:cache` safe defaults documented | No debug leakage in test responses; Filament/admin routes gated if present |
| **A03 Software Supply Chain** | `composer.lock`, `package-lock.json`, CI `composer audit` | Pin deps; run `composer audit` before handoff; document new packages | CI audit green or documented waiver with ticket; no unpinned critical CVEs |
| **A04 Cryptographic Failures** | Passwords (`Hash::make`), HTTPS, session cookies | Fortify hashing; `SESSION_SECURE_COOKIE` in prod; no plaintext secrets in DB/logs | Password rules enforced; sensitive fields not in logs/API resources |
| **A05 Injection** | Eloquent binding, `whereRaw` with `?`, validated search query | Never interpolate user input in SQL; validate/sanitize search/import parsers | Tests with malicious strings (`' OR 1=1--`, `; DROP`) do not alter behavior |
| **A06 Insecure Design** | Threat model in contracts: who can import, cancel, reindex | Document trust boundaries in plan; rate limits on auth/upload | QA plan covers abuse cases (concurrent import, oversized file) |
| **A07 Authentication Failures** | Fortify throttling, 2FA, session fixation, remember-me | Use Fortify features; `FortifyServiceProvider` rate limits; lock after failed logins | Brute-force throttling configured; logout invalidates session |
| **A08 Software & Data Integrity** | Signed URLs, job payloads, feed tokens | Verify uploaded file type/size server-side; queue jobs idempotent where needed | Upload rejects polyglot/mime spoof; no arbitrary path write |
| **A09 Logging & Alerting** | `Log::` without PII; failed auth/import logged | Log security events (failed policy, import cancel) without passwords/tokens | Evidence that critical denials are observable (test or log assertion) |
| **A10 Mishandling Exceptional Conditions** | Global handler, no stack traces to users | Catch domain exceptions; return safe Inertia/JSON errors | 500 responses do not expose stack/SQL in feature tests |

---

## Backend generator — must

1. **Authorize every mutating action** — policy or gate in Form Request `authorize()` or controller before side effects.
2. **Mass assignment** — explicit `$fillable` / `$guarded`; never `$guarded = []` on user-facing models.
3. **Validate all input** — dedicated Form Request classes; use `validated()` only.
4. **Scope queries** — `ImportJob::where('user_id', $user->id)` or policy-scoped bindings; route model binding must not resolve other users' records.
5. **File uploads** — validate `mimes`, `max`, store outside public web root; use `Storage` disks from config.
6. **API / Inertia resources** — expose minimum fields; no internal IDs or tokens unless required.
7. **Rate limiting** — auth and expensive endpoints (search, import upload) use `RateLimiter` or route middleware.
8. **Dependencies** — after `composer require`, run `composer audit`; fix or document blocking advisories.

### Acceptable / unacceptable

| Scenario | Acceptable | Unacceptable |
| --- | --- | --- |
| Update import job | `Gate::authorize('update', $importJob)` + owner scope | `$importJob->update($request->all())` without policy |
| Search query | Validated string + parameterized query / search client | Raw SQL with concatenated user input |
| Error response | Generic message + 403/422 | Exception message with SQL/table names to client |
| New dependency | Lock file updated, audit run | Unpinned `*` version on security-sensitive package |

---

## QA generator — must

1. Activate `qa-integration-testing-laravel` alongside this skill.
2. For **each mutating route** in the feature, add tests:

| Case | Expected |
| --- | --- |
| Guest | 401 or redirect to login |
| Authenticated, wrong owner | 403 or 404 (match app convention) |
| Authenticated, authorized | 2xx + correct side effects |
| Invalid / malicious input | 422, no DB corruption |

3. **Authz matrix** in `docs/epic/<epic>/plans/qa-planner/` must be copied into test class docblocks or trace table.
4. Include at least one **injection-style** negative for text inputs (search, CSV field, feed param) when applicable.
5. Run targeted PHPUnit before handoff; list command + result in evidence.

---

## Backend auditor — must

Fail closed (`auditor-fail-closed`). Verdict `blocked` when:

- Mutating endpoint lacks policy/gate evidence in code review.
- No negative authz test for new/changed routes.
- `composer audit` has unmitigated high/critical findings in scope.
- Mass assignment or unvalidated `$request->all()` on user input paths.

### Evidence table (minimum)

| ID | Check | Pass criteria |
| --- | --- | --- |
| SEC-01 | Authz matrix vs routes | Every POST/PUT/PATCH/DELETE covered |
| SEC-02 | Policy/gate in code | Matches contracts owner model |
| SEC-03 | Negative PHPUnit | Guest + wrong-user cases exist and pass |
| SEC-04 | Input validation | Form Requests for external input |
| SEC-05 | Supply chain | `composer audit` clean or waived with link |
| SEC-06 | Upload/import (if scope) | Size/type enforced server-side |

---

## QA auditor — must

- Reject (`rejected`) if authz matrix rows lack corresponding automated tests.
- `blocked` if only happy-path tests exist for mutating APIs.
- Verify injection/abuse cases from QA plan were executed or explicitly waived in `events.log`.
- Cross-check `application-security-gate` SEC-* rows in `audit-notes.md`.

---

## CI alignment

Read **`ci.blocking_jobs`** and **`ci.primary_workflow`** from `project-profile.yaml`. Supply-chain and static analysis must stay green via those jobs (in the kit's reference `ci.yml`, `php-quality` includes `composer audit` + PHPStan).

Repository CI must keep green:

- Supply chain gate from profile blocking jobs (e.g. `composer audit` inside `php-quality`)
- PHPStan — see `src/phpstan.neon`

Local (Docker): `docker compose exec <compose.app_service> composer audit`, `docker compose exec <compose.app_service> vendor/bin/phpstan analyse`.

---

## Handoff evidence

**Generator** handoff must list:

- Routes/policies touched
- Authz test class paths
- `composer audit` outcome (if deps changed)

**Auditor** `audit-notes.md` must include SEC-* table and OWASP rows with `pass` / `fail` / `n/a`.

---

## Filament / PHP admin hardening (mandatory on admin waves)

Use when the wave touches Filament panels, staff login, admin URL, or public site return-into-admin. **No exploit PoC, no payload recipes.** Invented `POST /admin/login` API-collection rows → `rejected` (backend-auditor).

| ID | Check | Pass | Fail |
| --- | --- | --- | --- |
| FIL-01 | Panel **id** vs **path** | `id('admin')` is the Filament panel key (policies, `authGuard`). URL is `Panel::path()` / `ADMIN_ROUTE_PREFIX`. Do not treat them as the same string. | Hardcoded path assumed equal to id after env prefix |
| FIL-02 | Login transport | Staff login is Livewire `authenticate()` + `rateLimit`, not a Laravel `POST /admin/login` form. Tests use `Livewire::test(Login::class)`. | Inventing POST login, Bruno handle, or `usleep` delay |
| FIL-03 | Throttle UX | Brute-force limit must become **HTTP 429 + Retry-After**, not only a Filament Notification. Unified failure copy (no email oracle). | 6th attempt still 200 + toast |
| FIL-04 | Prefix leak | Custom panel path is **not** an Inertia shared prop, Ziggy public site route, or CMS HTML. Public site `isSafeAppPath` blocks `/admin`, `/livewire`, `/filament`, **and** the live prefix. Nested-prefix PHPUnit sets `ADMIN_ROUTE_PREFIX` **before** `TestCase::setUp()`. | Prefix in Home `data-page`; `Config::set` after boot used as the only nested-path test |
| FIL-05 | Headers | Panel stack **and** nginx `docker/nginx/snippets/security-headers.conf`: `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, CSP. HTTPS configs include HSTS. `fastcgi_hide_header X-Powered-By`. HSTS must **not** be on HTTP (`default.conf` / `test.conf`). | Claiming CSP done from Filament middleware only; HSTS on HTTP test profile |
| FIL-06 | Residual (document, do not “fix” with a fake hide) | `/livewire/update` is global; password-reset mail contains the panel path; Referer from an admin tab can leak the path; obscurity ≠ auth. | Auditor claims the URL is undiscoverable after prefix change |

Common PHP/Filament admin mistakes to hunt (read-only): mass-assignment on staff models, SQL console kill-switch fail-open, debug/toolbar on prod, session `http_only`/`same_site`/`secure` env, Livewire rate-limit keyed only by IP (shared NAT).

---

## References

- [OWASP Top 10:2025](https://owasp.org/Top10/2025/)
- `docs/process/rules.md` — skill wiring
- `docs/templates/qa-planner/plan-qa-testing.md` — authz matrix section
- Laravel: [Authorization](https://laravel.com/docs/authorization), [Validation](https://laravel.com/docs/validation), [Fortify](https://laravel.com/docs/fortify)
