---
name: vue-ui-decomposition
description: Decompose monolithic Vue pages into focused panels and UI primitives. Profile/Search patterns — no 400-line SFCs.
---

# Vue UI Decomposition

## When to apply

Refactoring or new pages in `src/resources/js/Pages/**` and large `Components/**`.

## Rules

- Page orchestrates; panels handle one concern (`ProfileImportPanel`, `TwoFactorPanel`).
- Use `Components/UI/*` — no duplicated `inputClass` strings.
- Extract composables for API/polling (`useImportStatus`).
- Target: page SFC &lt; 200 lines; child &lt; 150.

## Acceptable

- `Profile/Edit.vue` composes `ProfileInformationPanel`, `PasswordPanel`, `TwoFactorPanel`.

## Unacceptable

- Single file: profile + 2FA + import + fake generation + polling.

## Plan first

Document decomposition in `plans/frontend-planner/` before large refactors.

## Reference

`docs/platform/plans/frontend-planner/profile-decomposition.md`
