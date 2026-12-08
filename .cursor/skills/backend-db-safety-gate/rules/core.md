# Core Rules

## Rule 1: DB-impact narrative required

- Every DB-changing change must explain risk, mitigation, and verification.

## Rule 2: Query/index coupling must be explicit

- Index decisions must reference actual query shapes or access patterns.

## Rule 3: Recovery path mandatory

- Migration strategy must define rollback or forward-fix approach.

## Anti-patterns

- "Add index just in case" without query rationale.
- Large-table migration without lock/latency consideration.
