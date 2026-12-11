---
name: ui-states
description: Contract-safe UI state matrix for Vue/Inertia — initial/loading/empty/error/partial plus long-text, per route, bound to approved props. For frontend-planner/generator/auditor and qa-generator when UI touches props, routes or state handling.
---

# UI States (state matrix + contract regression)

Merged from `vue-ux-states-checklist` + `frontend-contract-regression`.

## Matrix (every P0 route)

| State | Required | Pattern | Fixture |
| --- | --- | --- | --- |
| initial | yes | guide copy, no false spinner | — |
| loading | yes | `UiSpinner`, inputs disabled | slow/pending request |
| empty | yes | `UiEmptyState` with a next action | empty seeder |
| error | yes | `UiToast`/inline, previous content preserved; validation ≠ uiState error | failing endpoint |
| partial | if contract | skeleton or previous results | partial payload |
| long text | yes | wraps or truncates per recipe text budget, no overlap | stress seeder (long strings, 60-char unbroken token) |

The same matrix (× viewports 390/768/1280/1440) is what `ui-probes` executes — keep the route/state list in `docs/modules/<module>/increments/<NNN>/brief.md` § UX states as the probe input.

## Contract rules

1. Props, payload fields and route params map to approved contracts (`docs/modules/<module>/contracts/`). Undocumented field use → escalate, never silent fallback.
2. Optional fields are not assumed present; render the empty/partial path.
3. Admin-managed public copy: admin field → painted Vue verified by a parity test (`IT-<MODULE>-CMS-PARITY`), not by prop-only tests.
4. Temporary fallback only with expiry/removal note.

## Roles

- `frontend-planner`: copy the matrix into the plan with route rows + fixture names.
- `frontend-generator`: implement every row; add `data-ui` ids from the recipe.
- `frontend-auditor`: UIP-04 = every row has an implemented state **and** a probe/test; missing P0 state → `rejected`.
- `qa-generator`: negative/degraded states in smoke (`SM-*`).

## Failure

- Missing contract SSOT → `blocked`. Critical-flow regression without mitigation → `rejected`.
