---
name: design-live-consistency
description: Live/impl visual gate for frontend-auditor. Checks new UI against screen-recipe and Ui* kit (V-LIVE), not spec prose. Use after frontend-generator, before qa-auditor. Complements paper 35-pt design-consistency-audit.
---

# Design Live Consistency (V-LIVE)

## Role and responsibility

- Roles: `frontend-generator` (self-check), `frontend-auditor` (gate).
- Canonical recipe only: `plans/design-generator/screen-recipe.md`.

## Trigger

`frontend-auditor` on every epic that touches `src/resources/js/**` (new or substantially changed surfaces). Also `frontend-generator` self-check before handoff.

## Not this skill

- `design-auditor` stays **spec-level** (recipes + 35-pt on documents). Do not require that role to open a browser.
- Playwright baselines: `visual-qa-gate` after this gate.

## Workflow

1. Open epic **canonical** `plans/design-generator/screen-recipe.md`. Coder draft is not a substitute.
2. Diff `src/resources/js/**` against each P0 recipe row.
3. Fill **V-LIVE** table in `audit-notes.md` (template: `docs/process/templates/audit-notes.md`).
4. Missing recipe file for UI scope → `blocked`.
5. Any P0 V-LIVE fail → `rejected`.

## Checks (P0)

| ID | Pass | Fail |
| --- | --- | --- |
| V-LIVE-01 | New CTA uses `UiButton` / `KIT-BTN-*` | Raw `<button class="…bg-brand-700">` on new controls |
| V-LIVE-02 | New fields use `UiInput` / `UiSelect` / `UiLabel` | New `const inputClass =` or duplicated input chrome |
| V-LIVE-03 | empty/loading/error use `UiEmptyState` / `UiSpinner` / `UiToast` (or recipe-named equivalent) | Ad-hoc «Нет данных» `div` on new regions |
| V-LIVE-04 | New utility classes: `brand-*` / `slate-*`; no `violet-*` as brand, no `zinc-*` on new surfaces | Token drift in the diff |
| V-LIVE-05 | Each new region maps to a recipe KIT-ID (or chrome inventory id) | Region assembled without recipe |
| L-LIVE-01 | Layout matches recipe (page max-width, aside width/sticky) | e.g. nested `max-w-2xl` when recipe says C-10 / `KIT-PAGE-7XL` |

`n/a` allowed only with a one-line reason (legacy touch, non-UI file, admin-panel-only, etc.).

> **Kit note:** `Ui*` components, `KIT-*` / `C-*` ids and `brand-*` tokens are the reference naming of the Vue design kit. Rename them to your own kit (or create it — see `design-system-delivery`).

## Admin-panel chrome (when the epic ships admin lists/cards)

V-LIVE kit rows stay n/a. Still fail the auditor if the live admin panel (except the designated etalon list unless named) shows: nowrap overlay, clipped error codes, one-line slash headers, stacked header parts that wrap extra rows so header and cell are not parallel, **header/cell first-glyph delta > 2px** (etalon = 0; do not trust the cell *box* left), short badges wrapping because the column was squeezed, **or a table chewed at the card/list edge without horizontal scroll**. Headers: 1 word = 1 line, max 3 stacked levels. A PHPUnit admin chrome-overflow test is the blocking CSS catch. The project's admin Playwright rows (all lists / order-like stacks / scrolling line tables, with an `assertTableNotChewed` helper) must be green **before PO eye**.

## Must

- Score **per ID**, not `V-LIVE-01…05 pass`.
- Record routes / files inspected.
- Keep `auditor-fail-closed`: no approve on intent.

## Must not

- Replace `frontend-contract-regression` or Docker/build gates.
- Patch Vue to make the audit green.

## Lane note

V-LIVE is required on **all** lanes when UI is in scope (including `fast`). Screenshot/Playwright visual-verdict is additional — see `visual-qa-gate`.

## Done when

- Audit notes include a **per-ID** V-LIVE table (no collapsed `V-LIVE-01…05 pass`).
- Canonical generator `screen-recipe.md` was the comparison source.
- Each P0 fail is `rejected`; missing recipe for UI scope is `blocked`.
- Vue was not patched by this auditor to make the table green.
