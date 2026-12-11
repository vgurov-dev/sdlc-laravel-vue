---
name: frontend-contract-regression
description: Frontend regression skill focused on contract-safe UI behavior across happy, empty, partial, and error states.
---

# Frontend Contract Regression

## Trigger

Activate when frontend changes touch props/contracts/routes/state handling.

## Target roles

- `frontend-generator`
- `frontend-auditor`
- `qa-generator`

## Workflow

1. Identify changed contract surfaces (props, payload fields, route params).
2. Verify UI behavior for happy, empty, partial, and error states.
3. Validate route and contract conformance against approved docs.
4. Record regression evidence and unresolved mismatches.

## Output contract

- Evidence in frontend/qa artifacts under `docs/epic/<epic>/plans/...`.
- Handoff notes for runtime/release domains when risks remain.

## Must

- Include negative and degraded states in verification.
- Keep route/props expectations aligned with contracts.
- Escalate undocumented field usage.
- With admin-managed public copy: admin public fields → painted Vue. Prop-only tests are not a substitute (`IT-<EPIC>-CMS-PARITY`).

## Must Not

- Pass on happy path only.
- Treat undocumented backend behavior as stable contract.
- Hide contract mismatch via silent fallback.

## Acceptance Checks

- Smoke checks include negative/empty/error states.
- Contract-bound props and params are explicitly verified.
- Regressions have clear severity and owner.

## Borderline Cases

- Temporary fallback behavior allowed only with expiry/removal plan.
- Partial rollout can pass with explicit feature-flag assumptions.

## Failure / Blocked Response

- Missing contract source-of-truth -> `blocked`.
- Regression affecting critical flow without mitigation -> `failed`.

## References

- https://vuejs.org/guide/scaling-up/testing
- https://inertiajs.com/
