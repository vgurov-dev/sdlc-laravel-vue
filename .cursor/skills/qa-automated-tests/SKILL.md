---
name: qa-automated-tests
description: Write and run Laravel automated tests from approved plans: PHPUnit feature/unit (full Compose stack, service app), cross-layer integration (HTTP, validation, authz, DB, side effects) and contract verification (API/Inertia shape, invariants, backward compatibility).
---

# qa-automated-tests

Consolidated skill (docflow v2 token hygiene). Sections below were separate skills: `qa-executor-phpunit`, `qa-integration-testing-laravel`, `qa-contract-verification`.

## Part: qa-executor-phpunit

## QA Executor (PHPUnit) Skill

### When to use this skill

Use when the user asks to:
- generate automated PHP tests from approved QA plans
- implement PHPUnit `integration` (`src/tests/Feature/`) / `unit` tests for an already implemented feature
- turn `docs/epic/<epic>/plans/qa-planner/` into executable tests

### Inputs (source of truth)

- `docs/epic/<epic>/plans/qa-planner/<feature>.md`
- `docs/epic/<epic>/plans/qa-planner/detailed-cases.md` (if exists)
- `docs/epic/<epic>/plans/contracts-generator/` (contracts)
- `docs/epic/<epic>/REQUIREMENTS.md` (AC and clarifications)
- Code in `src/` (for routes/controllers/models that already exist)

### Output

- Add/modify PHPUnit tests under `src/tests/Feature/` (process layer **`integration`**) and `src/tests/Unit/`. Prefer `integration` for HTTP/Inertia/API. `feature` is a deprecated alias of `integration` — do not treat it as a second layer.
- Run the minimal relevant tests and report results.

### Full Compose stack (mandatory before generate/run)

Do **not** generate or run PHPUnit until the **entire default Docker Compose project** is up — not only `app`. **Primary location:** **Cursor environment** on the **PR branch** (`docs/process/pipeline.md` § QA execution). Shared VPS / staging compose is optional extra, **never** a substitute. Do **not** skip because compose is already up on the stand.

1. From the repository root (next to `docker-compose.yml`): `docker compose up -d` so **all** services for the default profile start.
2. Verify **every** service: `docker compose ps -a` (same checklist as **All services up (runtime-auditor)** in `.cursor/skills/docker-compose-runtime-preflight/SKILL.md`) — each daemon **Up** / **running**, not **Exited** (with the same `composer` / `ssr` exemptions).
3. Follow `.cursor/skills/docker-compose-runtime-preflight/SKILL.md` — use **`compose.required_up`** from profile (`compose.app_service`, `compose.http_service`, `compose.node_service` when npm/Vite applies).
4. **Profiles:** `inertia-ssr` / profile `ssr` — only if the feature explicitly needs SSR; otherwise default stack is enough.
5. **`composer`:** in this repo typically used as `docker compose run --rm composer …`; it may not stay Up — that is acceptable. Do not skip bringing up the rest of the stack because of `composer`.

If any required container is down, bring the stack up first, then proceed. **Blocked** until the full project stack is running (with the exceptions above).

### Core rules

- Prefer **`integration`** tests (`src/tests/Feature/`) for HTTP/Inertia/API behavior and validation. `@layer:integration` when tagged — not `@layer:feature`.
- Keep tests traceable: in each test class/file header (or first docblock) include references to `AC-*` / `UC-*` / QA case IDs where applicable.
- Do not change product code unless explicitly requested; focus on tests. If tests reveal missing hooks in code, raise it as an explicit issue.

### Complex testing scope (within PHPUnit role)

For each critical flow, attempt to cover:

- Happy path.
- Validation failure path.
- Authorization/permission path (if applicable).
- Contract shape/invariants (from `contracts-generator` artifacts).
- Side effects (queue/events/notifications/storage/external calls) using project-approved fakes.
- A small regression smoke assertion for the most important user-visible outcome.

If any axis is intentionally not covered, document the gap and reason.

### Live search engine vs Fake (SearchClient)

When Compose has the **`<search-service>` Up** and the change touches the search client / admin search service / public sort:

- Prefer at least one **Feature** test that hits the **real** engine for **Admin** scope (default sort) and one for each changed public sort token (a dedicated `*EngineOrderByLiveTest` is a good pattern).
- Keep Fake/mocked tests for contract shape and unhealthy-engine negatives.
- If the engine is down: `markTestSkipped` with explicit reason — **qa-auditor** must not approve search ORDER BY / Admin search deltas when live tests were skipped without a recorded waiver.

Document the Fake vs live split in the QA plan / evidence pack.

### Async jobs that touch external engines (search, Redis, disk) (mandatory)

When the feature **enqueues** a job whose success depends on the search engine, Redis, disk, or another Compose service:

| Assertion | Required? |
| --- | --- |
| `Queue::fake()` + `assertPushed` | Yes — enqueue contract |
| **`Bus::dispatchSync($job)` or `$job->handle(...)` against live stack** | **Yes** — success/failure path |
| Journal / UI terminal status matches job outcome | Yes |
| Operator-visible stage logs (if UI has «Посмотреть логи») | Yes — assert phase/event rows exist on success **and** failure |
| Exception message / `error_summary` not only generic toast | Prefer assert log contains root cause class/message |

**Forbidden:** mark reindex/import/search-sync “covered” with enqueue-only tests. That is how VPS «Ошибка / нет логов» escapes CI.

Before live job handle: run `<ensure-search-script>` when the job writes to the search index.

### Search seed matrix (bug-hunt)

For any search grammar wave, the QA plan **must** include short edge seeds from the ТЗ, not only long article-like fixtures:

- trailing quote + space-as-one with positive **and** negative length controls
- trailing quote + wildcard (`*`) variants
- explicit **non-hit** when the gap count does not match

Missing short seeds = planner/generator defect even if longer twins are green.

### Admin action surface

Assert the **UC screen** from requirements (e.g. a Clear action on the row actions of the named resource, not on a sibling list). Passing a test on the wrong Livewire/admin page is a **fail** for qa-auditor.

### Required workflow

0. **Stack:** confirm full Compose is up per **Full Compose stack** above; record `docker compose ps` snippet or note in evidence if the user requires traceability.
1. Read QA plan and detailed cases; build a mapping table `case -> test method`.
2. Identify existing routes and controllers (do not invent endpoints).
3. Generate tests using Laravel conventions:
   - Create tests via Artisan in Docker: `docker compose exec app php artisan make:test --phpunit ... --no-interaction`
4. Implement assertions for:
   - validation errors
   - authorization (if required)
   - happy-path responses and data shape (per spec contracts)
5. Run the smallest relevant test set **in the Cursor environment**:
   - `docker compose exec app php artisan test --compact --filter=...`
6. Record **QA run evidence**: environment name, `git rev-parse HEAD`, commands, pass/fail counts or log excerpt — for `qa-auditor` and the PR.
7. If failing, fix tests (not production code) unless user asks.

### Applicability formula

- **When to apply:** approved QA plan exists and feature implementation is present.
- **Must:** map `case -> test`, use existing routes/contracts only, assert behavior and invariants, run minimal relevant tests **in the Cursor environment**, record **QA run evidence**.
- **Must not:** invent endpoint names, assert unstable full payloads when key-field checks are enough, silently ignore contract mismatches, skip the Cursor-env run because compose is already up on a shared stand, treat GitHub Actions as the Playwright/E2E gate.
- **Done when:** generated/updated tests pass targeted Cursor-env run, traceability is explicit, unresolved gaps are listed, **QA run evidence** is recorded for the auditor and the PR.
- **If conflict:** `REQUIREMENTS.md` + approved QA plan + approved spec contracts override assumptions.

### Docker Compose commands (mandatory in this repo)

- Preconditions: **full project stack** running (`docker compose up -d`), not an isolated `app` container only — see **Full Compose stack**.
- Create tests: `docker compose exec app php artisan make:test --phpunit <Name> --no-interaction`
- Run tests: `docker compose exec app php artisan test --compact ...`

### Test design patterns

- Use factories where available; do not hardcode DB state unless required.
- Avoid brittle assertions on full JSON blobs; assert key fields and invariants.
- For Inertia: assert component name and required props presence/shape (follow existing project patterns).

### Acceptable / Unacceptable examples

- **API response assertions**
  - Acceptable: assert status + required keys/types/domain invariants from contract.
  - Unacceptable: assert entire JSON object order/content when not contractually required.
- **Authorization**
  - Acceptable: separate test for forbidden access (403/redirect) and allowed role access.
  - Unacceptable: testing only privileged user and assuming access control works.
- **Validation**
  - Acceptable: focused invalid payload per critical rule (`required`, format, boundary).
  - Unacceptable: only one generic invalid test for all validation rules.
- **Side effects**
  - Acceptable: `Queue::fake()`/`Event::fake()` with explicit dispatch assertions.
  - Unacceptable: no assertion that side effect occurred in flows where it is required behavior.

### Borderline cases to flag explicitly

- QA case is ambiguous: implement clear part and raise append-only clarification using project formula.
- Legacy unstable fixture/data setup: keep minimal deterministic setup; do not over-refactor production code.
- Contract drift found during tests: report mismatch as blocking risk, do not auto-adjust expected behavior.
- Test runtime is high: prioritize impacted tests now, recommend full suite as follow-up gate.

### What to do when information is missing

- If QA plan is approved but lacks specifics, create tests for the clearly specified AC/flows, and list remaining gaps as questions using the SA question formula (UC — Ситуация — Проблема) in docs (append-only).

## Part: qa-integration-testing-laravel

## QA Integration Testing (Laravel)

### When to use this skill

Use when the task requires integrated verification of Laravel feature behavior (not only isolated units), especially for HTTP flows and side effects.

Process layer name: **`integration`** (`@layer:integration`). On-disk path: `src/tests/Feature/`. `feature` is a **deprecated alias**, not a second layer.

**Always pair with** `.cursor/skills/application-security-gate/SKILL.md` for mutating routes — authz negative tests are mandatory, not optional integration extras.

### Inputs (source of truth)

- `docs/epic/<epic>/REQUIREMENTS.md`
- `docs/epic/<epic>/plans/contracts-generator/`
- `docs/epic/<epic>/plans/qa-planner/` — including **authz matrix**
- Existing implementation in `src/`

### Applicability formula

- **When to apply:** feature is implemented and QA/spec docs are approved.
- **Must:** verify cross-layer behavior (route/controller/request/policy/model/side effects); keep tests traceable to AC/UC/QA cases and authz matrix rows.
- **Must not:** invent endpoints, payload fields, or business rules not present in approved docs/code.
- **Done when:** critical flows include happy + negative + authorization (guest, wrong owner, authorized) + side-effect assertions and targeted tests pass.
- **If conflict:** approved requirements/specs/pipeline rules override assumptions.

### Integration coverage checklist

- Validation failures and boundary values.
- Authorization/role checks — **guest**, **wrong owner**, **authorized** (per authz matrix).
- Contract shape and invariants for returned data.
- Side effects via project-approved fakes (`Queue`, `Event`, `Notification`, `Mail`, `Http`, storage).
- **For jobs that call the search engine / import / reindex:** also run **one live** `dispatchSync` / `handle()` path (see `qa-automated-tests` § Async jobs). `Queue::fake()` alone is insufficient.
- DB state transitions where business-critical — including journal **phase/event** rows when the UI exposes «Посмотреть логи».
- Injection-style negatives on text inputs when feature accepts free text (search, CSV, feeds).
- Correct Filament **surface** (resource/page named in UC), not a convenient sibling page.

### Acceptable / Unacceptable examples

- **Route behavior**
  - Acceptable: test sends real HTTP request and asserts status, key payload fields, and persisted effect.
  - Unacceptable: only unit-test service method and assume route middleware/validation works.
- **Authorization**
  - Acceptable: explicit tests for guest, forbidden actor (wrong owner), and allowed actor — mapped to authz matrix row.
  - Unacceptable: only privileged user tested; missing guest or IDOR case.
- **Side effects**
  - Acceptable: `Queue::fake()` + explicit dispatch assertions.
  - Unacceptable: no assertion for required asynchronous behavior.
- **Security**
  - Acceptable: `actingAs($otherUser)->post(...)` expects 403/404; malicious string in search returns safe empty/422.
  - Unacceptable: security cases deferred to manual testing without waiver in `events.log`.

### Borderline cases to flag explicitly

- Legacy flow hard to isolate: keep deterministic test setup, report remaining fragility.
- Inconsistent contract vs implementation: raise a blocking mismatch instead of silently adapting.
- High runtime due to integration depth: run impacted subset now, recommend full suite gate as follow-up.
- 403 vs 404 convention: match existing app policy; document in test if ambiguous.

### Shared SearchClient — paired Admin + public

Deltas to the shared search client, engine ORDER BY, or the admin search service require **integration** coverage on **both**:

1. Admin search (live engine when `<search-service>` is Up — not Fake-only), and
2. Public search (default path + each changed sort token when ORDER BY / sort tokens change).

Healthy container alone is insufficient; exercise the PHP search path that Admin uses (default sort).

## Part: qa-contract-verification

## QA Contract Verification

### When to use this skill

Use when requirements/spec contracts exist and tests must prove implementation conformity (API responses, props shape, validation constraints, domain invariants).

### Inputs (source of truth)

- `docs/epic/<epic>/traceability/*` — UC, BR, `traceability-matrix.yaml` (oracles)
- `docs/epic/<epic>/REQUIREMENTS.md` — frame, open questions
- `docs/epic/<epic>/plans/contracts-generator/` — API/DB/Inertia published language
- `docs/epic/<epic>/plans/qa-planner/`
- Current code and tests in `src/`

### Applicability formula

- **When to apply:** traceability + contract documents approved; code exists.
- **Must:** assert required fields, types, invariants from **BR** and contracts; UC flows from matrix P0.
- **Must not:** assert unstable incidental details not required by BR/contract.
- **Done when:** critical matrix P0 rows have deterministic assertions; mismatches documented as `GAP-*`.
- **If conflict:** approved `traceability/` + contracts; code is wrong unless `Q-*`/`delta:scope` open.

### Contract verification checklist

- Required response keys/props are present.
- Value types and nullable rules align with contract.
- Domain invariants are enforced (ranges, state transitions, required associations).
- Error shape/status for invalid input aligns with agreed behavior.
- Backward-compatible expectations are validated where documented.

### Acceptable / Unacceptable examples

- **Data shape assertions**
  - Acceptable: assert required keys/types and essential invariants.
  - Unacceptable: strict-compare full response payload when order/extra metadata is unspecified.
- **Error contracts**
  - Acceptable: assert status code + expected validation keys.
  - Unacceptable: assert full localized text message unless contract explicitly requires exact wording.
- **Inertia props**
  - Acceptable: assert required prop presence/shape.
  - Unacceptable: asserting every optional prop by default.

### Borderline cases to flag explicitly

- Contract omits field optionality/nullability: mark as ambiguous and request clarification.
- Implementation diverges from contract but product relies on it: escalate as decision point, do not silently normalize.
- Non-deterministic fields (timestamps/IDs): assert pattern/invariant, not fixed literal values.

### Acceptance and failure protocol (from the upstream framework core policy)

- Every critical contract clause maps to at least one effective assertion; positive **and** negative protocol behavior is covered; compatibility outcomes are explicit.
- No unresolved critical mismatch; evidence is reproducible via the configured runner.
- Do **not** assert unspecified ordering, metadata or exact wording; never use current behavior as the contract source of truth; do not guess omitted optionality/nullability.
- Ambiguous contract → `blocked` with a precise question to the contract owner. Implementation mismatch → `rejected` with deterministic reproduction. If the implementation is relied upon but differs from the contract, require an explicit contract decision — approve neither interpretation by default.
