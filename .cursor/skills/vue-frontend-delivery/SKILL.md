---
name: vue-frontend-delivery
description: Deliver Vue/Inertia frontend from agreed plans only. Mirror laravel-backend-delivery — inputs = REQUIREMENTS, design-spec, contracts, qa-plan, approved frontend-plan.
---

# Vue Frontend Delivery

## Role and responsibility

- Role: Vue/Inertia frontend developer (`frontend-planner`, `frontend-generator`).
- Scope: `src/resources/js/**`, Inertia pages, client routing, UI state handling.
- Primary quality goals: contract-safe data, complete UX states, design-concept compliance, reproducible verification.

## Mandatory source of truth

Implement **only** from:

- `docs/epic/<epic>/REQUIREMENTS.md`
- Epic `design-spec-no-figma.md` (or approved Figma plan + spec)
- Epic `plans/design-generator/screen-recipe.md` (UI stop if missing)
- `docs/epic/<epic>/plans/contracts-generator/` (Inertia props, `uiState`, validation)
- `docs/epic/<epic>/plans/qa-planner/` (approved test plan when exists)
- **Agreed** `docs/epic/<epic>/plans/frontend-planner/*.md` or `frontend-generator/*.md` plan
- Visual: `docs/platform/design-system/READ_INDEX.md` then handbook §3 + recipes + `Ui*`

If design-spec, **canonical** `plans/design-generator/screen-recipe.md`, or contracts are missing for UI epic, **stop** and list gaps. Coder draft is not a substitute.

## Required workflow per feature

1. Read inputs above; open handbook §3 for route → concept § map.
2. Create or refine plan at `docs/epic/<epic>/plans/frontend-planner/frontend-plan.md` (template: `docs/templates/frontend-planner/frontend-plan.md`).
3. Align plan with user/PO before coding (status block in plan).
4. Implement using:
   - `vue-component-architecture` — boundaries, props/emits
   - `tailwindcss-development` — layout and tokens
   - `vue-inertia-contract-safety` — data shape
   - `design-spec` — recipe rows, UI-IDs (`data-ui`), citation budget
   - `ui-states` — state matrix incl. long-text
5. Before auditor handoff:
   - `docker compose` preflight + `node` Up
   - `frontend-docker-integration-gate` + `vue-testing-and-smoke-gate`
   - `ui-probes` — `ui-static-lint.py --changed` + live probes green
   - `git-branch-handoff-preflight` — commit + push
6. PR description: citation budget (RECIPE-ID + KIT-ID + one handbook §3 §) + DC-* (handbook §6).

## Docker / npm policy

From repo root when stack is up:

- `docker compose exec node npm run build`
- optional: `docker compose exec node npm run lint`
- Route-level smoke for every changed page (empty, error, happy minimum).

Do not mark done with host-only `npm` while `node` is down.

## Testing policy

- Follow `qa-planner` rows for frontend/smoke layers when present.
- `ui-states`: happy, empty, partial, error, long-text per contract.
- Visual: spot-check in browser; record routes tested in handoff evidence.

## Must

- Match `uiState` and region layout from design-spec + **screen-recipe** + contracts.
- Handle loading/empty/error explicitly — no silent swallow.
- Use named routes from contracts / Laravel route list.
- New controls: `@/Components/UI` only (`RECIPE-FORM-STACK`).

## UI kit enforcement (frontend-auditor)

- **New** form fields/buttons in PR diff → must import from `@/Components/UI/*`.
- Duplicated `const inputClass =` in new files → `rejected` (extend `UiInput` or waiver in audit-notes).
- Legacy files touched only for bugfix → `minor_drift` + migration note OK.

- Ship without design-spec alignment when design stage was in scope.
- Hand off to `frontend-auditor` without build + smoke evidence.

## References

- `.cursor/skills/laravel-backend-delivery/SKILL.md` (parity reference)
- `docs/templates/frontend-planner/frontend-plan.md`
- `docs/templates/frontend-generator/vue-frontend.md`
