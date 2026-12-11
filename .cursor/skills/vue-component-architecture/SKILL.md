---
name: vue-component-architecture
description: Enforce maintainable Vue component architecture for Vue 3 + Inertia projects: clear boundaries, explicit contracts, and readable templates.
---

# Vue Component Architecture

## When to use this skill

Use when creating or refactoring Vue pages/components/composables in this repository.

## Applicability formula

- **When to apply:** any change in SFC structure, component boundaries, props/emits, or composables.
- **Must:** keep one clear responsibility per component; expose explicit `props`/`emits`; keep templates readable.
- **Must not:** create monolithic SFCs that mix UI, data fetching, and orchestration in one block.
- **Done when:** changed components are decomposed appropriately and contracts are explicit.
- **If conflict:** project conventions and existing architecture win; apply minimal safe refactor in touched area.

## Rules

- Keep page-level components orchestration-focused; extract reusable UI/behavior to child components/composables.
- Prefer domain names for components and methods (`SearchFiltersPanel`, `applySymbolFilter`) over generic names.
- Move heavy template logic to `computed`/methods/composables.
- Keep side effects explicit and localized.

## Acceptable / Unacceptable

- **Component boundaries**
  - Acceptable: page composes multiple focused child components.
  - Unacceptable: single 400+ line component handling table, modal, form, and API orchestration.
- **Contracts**
  - Acceptable: typed and explicit `props` plus domain-specific emits.
  - Unacceptable: generic `change` events with ambiguous payload.
- **Template readability**
  - Acceptable: concise template with named computed state.
  - Unacceptable: deeply nested ternaries and chained expressions inline.

## Borderline cases to flag explicitly

- Intentional temporary duplication to ship urgent fix: allowed only with explicit follow-up note.
- Legacy component too risky to split fully: clean touched section and document remaining debt.
- Refactor may break snapshot/visual assumptions: call out risk and validation steps.

## Page decomposition (merged from `vue-ui-decomposition`)

- Page orchestrates; panels own one concern (e.g. `ProfileInformationPanel`, `TwoFactorPanel`); API/polling lives in composables (`useImportStatus`).
- Mount `Components/UI/*`; no duplicated `inputClass` strings; keep recipe `data-ui` ids on panel roots.
- Target size: page SFC < 200 lines, child < 150. Larger refactors: document the split in `docs/modules/<module>/increments/<NNN>/brief.md` first.
