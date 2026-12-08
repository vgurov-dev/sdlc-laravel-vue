---
name: qa-contract-verification
description: Verify that implemented behavior matches approved contracts and requirements. Focuses on API/Inertia data shape, invariants, and backward-compatibility expectations.
---

# QA Contract Verification

## When to use this skill

Use when requirements/spec contracts exist and tests must prove implementation conformity (API responses, props shape, validation constraints, domain invariants).

## Inputs (source of truth)

- `docs/epic/<epic>/traceability/*` — UC, BR, `traceability-matrix.yaml` (oracles)
- `docs/epic/<epic>/REQUIREMENTS.md` — frame, open questions
- `docs/epic/<epic>/plans/contracts-generator/` — API/DB/Inertia published language
- `docs/epic/<epic>/plans/qa-planner/`
- Current code and tests in `src/`

## Applicability formula

- **When to apply:** traceability + contract documents approved; code exists.
- **Must:** assert required fields, types, invariants from **BR** and contracts; UC flows from matrix P0.
- **Must not:** assert unstable incidental details not required by BR/contract.
- **Done when:** critical matrix P0 rows have deterministic assertions; mismatches documented as `GAP-*`.
- **If conflict:** approved `traceability/` + contracts; code is wrong unless `Q-*`/`delta:scope` open.

## Contract verification checklist

- Required response keys/props are present.
- Value types and nullable rules align with contract.
- Domain invariants are enforced (ranges, state transitions, required associations).
- Error shape/status for invalid input aligns with agreed behavior.
- Backward-compatible expectations are validated where documented.

## Acceptable / Unacceptable examples

- **Data shape assertions**
  - Acceptable: assert required keys/types and essential invariants.
  - Unacceptable: strict-compare full response payload when order/extra metadata is unspecified.
- **Error contracts**
  - Acceptable: assert status code + expected validation keys.
  - Unacceptable: assert full localized text message unless contract explicitly requires exact wording.
- **Inertia props**
  - Acceptable: assert required prop presence/shape.
  - Unacceptable: asserting every optional prop by default.

## Borderline cases to flag explicitly

- Contract omits field optionality/nullability: mark as ambiguous and request clarification.
- Implementation diverges from contract but product relies on it: escalate as decision point, do not silently normalize.
- Non-deterministic fields (timestamps/IDs): assert pattern/invariant, not fixed literal values.

## Acceptance and failure protocol (from AIDevWorkflow core policy)

- Every critical contract clause maps to at least one effective assertion; positive **and** negative protocol behavior is covered; compatibility outcomes are explicit.
- No unresolved critical mismatch; evidence is reproducible via the configured runner.
- Do **not** assert unspecified ordering, metadata or exact wording; never use current behavior as the contract source of truth; do not guess omitted optionality/nullability.
- Ambiguous contract → `blocked` with a precise question to the contract owner. Implementation mismatch → `rejected` with deterministic reproduction. If the implementation is relied upon but differs from the contract, require an explicit contract decision — approve neither interpretation by default.
