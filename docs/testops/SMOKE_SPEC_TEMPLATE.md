# Smoke spec — `<area>`

**Owner:** qa-planner
**Runner:** `qa-e2e-smoke` (Playwright) — see the skill for commands
**Blocking for merge:** yes

## Preconditions

- Stack up per `docker-compose-runtime-preflight` (declared services healthy).
- Seed/fixture state: `<describe>`.

## Scenarios

| ID | Scenario | Steps | Expected | Mode |
| --- | --- | --- | --- | --- |
| SM-<AREA>-01 | `<happy path>` | 1. … 2. … | … | auto |
| SM-<AREA>-02 | `<critical negative>` | 1. … | 403/422/error state, no data leak | auto |
| SM-<AREA>-03 | `<visual/UX check>` | 1. … | … | manual |

## Evidence

- Auto: test run output linked from QA generator notes.
- Manual: checklist with date + actor in `docs/modules/<module>/increments/<NNN>/brief.md`.
