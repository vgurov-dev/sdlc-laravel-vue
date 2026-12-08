---
name: backend-docker-integration-gate
description: Mandatory final integration gate for Laravel backend work in Docker Compose. Ensures service health, runtime checks, and targeted test pass before marking work done.
---

# Backend Docker Integration Gate

**Prerequisite:** `.cursor/skills/docker-compose-runtime-preflight/SKILL.md` — stack must be up before integration evidence counts; auditors and generators must not skip this.

## When to use this skill

Use for any backend task that changes Laravel runtime behavior: routes, controllers, requests, services, models, migrations, jobs, or search/query logic.

## Applicability formula

- **When to apply:** after implementation and before final `done` status.
- **Must:** verify Docker service health, check Laravel runtime logs for the touched flow, run targeted tests.
- **Must not:** mark task done with uninvestigated `500` errors, failing targeted tests, or unhealthy containers.
- **Done when:** containers are healthy, touched endpoint/use-case behaves correctly, and targeted backend tests pass.
- **If conflict:** safety and runtime correctness win over speed; report blocked state if environment is not runnable.

## Mandatory checks (repo standard)

Run from repo root:

1. Service state:
   - `docker compose ps`
2. App logs around failure (if endpoint fails or 5xx seen):
   - `docker compose logs --tail=200 app`
3. Targeted test for changed behavior:
   - `docker compose exec app php artisan test --compact --filter=<RelevantTestOrCase>`
   - or file-level run for the changed feature test.
4. **Queued jobs + external engines such as search (when touched):**
   - Confirm `queue-worker` **Up** and can reach `<search-service>` (same Compose network).
   - Prefer a live job run in tests or one-shot: `docker compose exec app php artisan tinker --execute '…dispatchSync…'` / Feature `Bus::dispatchSync`.
   - On failure: `docker compose logs --tail=200 queue-worker` **and** `app` — do not close on enqueue-only green.
   - If UI journal has «Посмотреть логи», verify phase/event rows are written on success and failure paths.

If migrations were changed:

- include migration step verification in integration notes (`manuals/integration.md`) and ensure tests run on current schema.

## Pre-merge full suite (orchestrator / PO gate)

When the wave is at **`ready_po_eye`** and the PR changes `src/**` (or PO commands a full run):

1. Run **full** suite: `docker compose exec app php artisan test --compact`.
2. Save log to `/opt/cursor/artifacts/` and note pass/fail counts in epic QA evidence.
3. **If red:** list each failing test; attach excerpt; classify **this-PR vs pre-existing on base branch**; do not hide behind focused green packs.
4. Merge remains a **PO command** — full-suite red blocks a «green» claim until PO accepts residual or fixes land.

## Acceptable / Unacceptable

- **Runtime verification**
  - Acceptable: reproduce `/search` issue, inspect `app` logs, fix root cause, re-run targeted test.
  - Unacceptable: rely only on static code review and skip runtime checks after a known 500.
- **Test scope**
  - Acceptable: focused tests during impl; **full suite before merge** with failure signaling.
  - Unacceptable: no test run because "code looks correct"; claim merge-ready while full suite is red without PO-visible failure list.
- **Status reporting**
  - Acceptable: explicit note "containers healthy + endpoint OK + targeted test pass" during impl; at ready_po_eye include full-suite counts.
  - Unacceptable: status `done` / `ready_po_eye` without runtime evidence or with silent full-suite red.

## Borderline cases to highlight

- Containers are up but endpoint still 500: treat as backend integration bug until logs prove otherwise.
- Endpoint works manually but test fails: do not ignore; investigate fixture/environment mismatch and document.
- Tests pass but logs show repeated runtime warnings/exceptions: flag as risk, do not silently close.
