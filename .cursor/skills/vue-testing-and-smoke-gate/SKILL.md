---
name: vue-testing-and-smoke-gate
description: Define mandatory frontend verification before completion: deterministic test checks where available and route-level smoke validation against running stack.
---

# Vue Testing and Smoke Gate

## When to use this skill

Use before finalizing frontend tasks that modify behavior, UI state handling, navigation, filtering, or data rendering.

## Applicability formula

- **When to apply:** after implementation and before final `done`.
- **Must:** run available frontend verification commands and perform route-level smoke checks for changed flow.
- **Must not:** mark done on build-only confidence when runtime behavior is unverified.
- **Done when:** relevant checks pass or unresolved gaps are explicitly reported with risk.
- **If conflict:** project-approved commands and pipeline gates define minimum checks.

## Verification steps

- Run project-approved frontend commands in Docker context (e.g. build/lint/test scripts if present).
- Validate changed page/flow manually against running backend stack.
- Confirm handling of empty, loading, and error states for touched feature.
- If runtime failure appears (4xx/5xx/contract mismatch), escalate and block `done`.
- **CMS/settings parity (when admin-managed public copy exists):** open the admin settings screen mentally against each touched public page. Filled CMS fields must paint (HTML via `v-html` in a CMS-body wrapper where the admin control is a rich editor). Inertia settings props being present is not proof. Run the project's admin→public parity PHPUnit test + the Playwright KEEP rows. Do not strip rich-HTML fields into mock-only steps.


## Acceptable / Unacceptable

- **Checks**
  - Acceptable: build passes and target flow smoke-tested with expected UI outcomes.
  - Unacceptable: only lint/build run, no route-level smoke validation.
- **State handling**
  - Acceptable: explicit assertions/manual verification for empty and error states.
  - Unacceptable: only ideal data scenario is validated.
- **Reporting**
  - Acceptable: clear record of what was tested and what remains unverified.
  - Unacceptable: vague "works locally" without commands/flow evidence.

## Borderline cases to flag explicitly

- Frontend commands unavailable in repo: mark as limitation and propose minimal agreed alternative.
- Manual smoke passes but intermittent failure exists: do not close as done; report flakiness risk.
- Backend instability blocks frontend verification: set `blocked` with dependency note.
