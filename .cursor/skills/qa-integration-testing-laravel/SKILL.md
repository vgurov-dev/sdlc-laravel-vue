---
name: qa-integration-testing-laravel
description: Plan and implement Laravel integration-focused automated checks from approved requirements, specs, and QA plans. Covers cross-layer behavior (HTTP, validation, authz, DB, side effects) without inventing new product behavior.
---

# QA Integration Testing (Laravel)

## When to use this skill

Use when the task requires integrated verification of Laravel feature behavior (not only isolated units), especially for HTTP flows and side effects.

Process layer name: **`integration`** (`@layer:integration`). On-disk path: `src/tests/Feature/`. `feature` is a **deprecated alias**, not a second layer.

**Always pair with** `.cursor/skills/application-security-gate/SKILL.md` for mutating routes — authz negative tests are mandatory, not optional integration extras.

## Inputs (source of truth)

- `docs/epic/<epic>/REQUIREMENTS.md`
- `docs/epic/<epic>/plans/contracts-generator/`
- `docs/epic/<epic>/plans/qa-planner/` — including **authz matrix**
- Existing implementation in `src/`

## Applicability formula

- **When to apply:** feature is implemented and QA/spec docs are approved.
- **Must:** verify cross-layer behavior (route/controller/request/policy/model/side effects); keep tests traceable to AC/UC/QA cases and authz matrix rows.
- **Must not:** invent endpoints, payload fields, or business rules not present in approved docs/code.
- **Done when:** critical flows include happy + negative + authorization (guest, wrong owner, authorized) + side-effect assertions and targeted tests pass.
- **If conflict:** approved requirements/specs/pipeline rules override assumptions.

## Integration coverage checklist

- Validation failures and boundary values.
- Authorization/role checks — **guest**, **wrong owner**, **authorized** (per authz matrix).
- Contract shape and invariants for returned data.
- Side effects via project-approved fakes (`Queue`, `Event`, `Notification`, `Mail`, `Http`, storage).
- **For jobs that call the search engine / import / reindex:** also run **one live** `dispatchSync` / `handle()` path (see `qa-executor-phpunit` § Async jobs). `Queue::fake()` alone is insufficient.
- DB state transitions where business-critical — including journal **phase/event** rows when the UI exposes «Посмотреть логи».
- Injection-style negatives on text inputs when feature accepts free text (search, CSV, feeds).
- Correct Filament **surface** (resource/page named in UC), not a convenient sibling page.

## Acceptable / Unacceptable examples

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

## Borderline cases to flag explicitly

- Legacy flow hard to isolate: keep deterministic test setup, report remaining fragility.
- Inconsistent contract vs implementation: raise a blocking mismatch instead of silently adapting.
- High runtime due to integration depth: run impacted subset now, recommend full suite gate as follow-up.
- 403 vs 404 convention: match existing app policy; document in test if ambiguous.

## Shared SearchClient — paired Admin + public

Deltas to the shared search client, engine ORDER BY, or the admin search service require **integration** coverage on **both**:

1. Admin search (live engine when `<search-service>` is Up — not Fake-only), and
2. Public search (default path + each changed sort token when ORDER BY / sort tokens change).

Healthy container alone is insufficient; exercise the PHP search path that Admin uses (default sort).
