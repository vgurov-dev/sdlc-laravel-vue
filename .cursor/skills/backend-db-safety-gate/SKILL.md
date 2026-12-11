---
name: backend-db-safety-gate
description: Backend and runtime DB safety skill for migration/index/query-shape changes, with explicit risk narrative and verification evidence.
---

# Backend DB Safety Gate

## Trigger

Activate when backend changes involve migrations, indexes, query shape, or DB constraints.

## Target roles

- `backend-generator`
- `backend-auditor`
- `runtime-auditor`

## Workflow

1. Identify DB-impacting changes and affected hot paths.
2. Validate migration safety and rollback/forward-fix posture.
3. Assess index strategy against query patterns.
4. Record DB risk narrative and verification evidence.
5. Gate handoff to runtime/release on DB safety outcome.

## Output contract

- DB-impact notes in domain artifacts in `docs/modules/<module>/increments/<NNN>/brief.md` § backend and `docs/modules/<module>/data-spec.yaml`.
- Evidence links for migration/index verification.

## Must

- Include migration safety rationale.
- Assess index impact for critical query paths.
- Define recovery path for failed migration scenarios.

## Must Not

- Apply schema changes without risk narrative.
- Assume rollback is trivial for irreversible operations.
- Ignore lock/contention risk on large tables.

## Acceptance Checks

- DB-impact note exists with risk + mitigation.
- Index/query reasoning is explicit and tied to hot paths.
- Auditor verdict confirms DB safety readiness.

## Borderline Cases

- Irreversible migration allowed only with explicit operational acceptance.
- Temporary index compromise allowed only with follow-up optimization ticket.

## Failure / Blocked Response

- Missing DB verification evidence -> `blocked`.
- Unsafe migration/index strategy without mitigation -> `failed`.

## References

- https://www.postgresql.org/docs/current/indexes.html
- https://laravel.com/docs/13.x/migrations
