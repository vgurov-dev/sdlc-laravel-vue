---
name: visual-qa-gate
description: Post-frontend-auditor visual QA. Writes visual-verdict.md from a Playwright suite or HTTP/browser screenshots. On standard/critical UI the required artifact is the verdict file, not Playwright-only. Playwright packet is approved; HTTP screenshots remain valid evidence.
---

# Visual QA Gate

## Trigger

After `frontend-auditor` → `approved` for UI epics, before `qa-auditor` sign-off on visual P0 rows.

## Prerequisite

- Lanes **`standard` / `critical` + UI scope:** this gate is **required** before `qa-auditor` may `approved` visual P0 rows (`config.yaml` `required_lanes`).
- Lane **`fast`:** optional if GAP-UI screenshots already exist in QA evidence; otherwise still recommended.
- A Playwright visual-gate approval packet (e.g. `docs/platform/plans/qa-planner/playwright-visual-gate-approval.md`, create per project) → **approved** for the Playwright suite path. If the packet is not approved, still write `visual-verdict.md` from HTTP/browser screenshots when the role runs — do not skip the verdict file on required lanes.
- Docker stack up + `docker compose exec node npm run build`

## Workflow

1. Run visual suite: `cd tests/visual && npm test` (or `npx playwright test` from `tests/smoke` with visual project).
2. Capture full-page screenshots for baseline routes (e.g. `/`, a list/search page, an account page; + empty/error states when feasible).
3. Compare drift vs Figma frame or `design-spec-no-figma.md` + Design System.
4. Write `docs/epic/<epic>/plans/qa-planner/visual-verdict.md` (template: `docs/templates/qa-planner/visual-verdict.md`).
5. Per-page score: `consistent` | `minor_drift` | `reject` + screenshot paths.
6. Fill **UX-H + UX-CR** on the same doc (`.cursor/skills/ux-heuristic-audit/SKILL.md`). Hunt crooked chrome on the screenshots: two primaries, mixed button heights, same look ≠ same behavior, stacked header lines not parallel with cell lines, **header/cell first-glyph delta > 2px** (the designated etalon list = 0). Any applicable `0` → overall `reject` even if pixels match the spec. Header∥cell is a **blocking visual-QA bug**, not a PO-eye find.

## Verdict doc

| Page | Score | Evidence |
|------|-------|----------|
| `/` | consistent | `tests/visual/screenshots/home.png` |
| `/list` | minor_drift | NB: filter spacing |

## Must

- Record commands and screenshot paths in evidence.
- Fail closed if the **verdict file** is missing on `standard`/`critical` UI → qa-auditor `blocked`.
- Fail closed if Playwright approval missing **and** this run claimed a Playwright suite — `blocked` (HTTP screenshots still allowed as the verdict evidence).
- Fill UX-H + UX-CR per P0 page (`.cursor/skills/ux-heuristic-audit/SKILL.md`). Any applicable `0` or missing tables on new runs → overall `reject`.

## Admin-panel chrome (admin lists; Filament or equivalent)

> **Kit note:** generalized from a Filament admin. Class names, test names and smoke IDs below are **placeholders** — map them to your admin panel. Pick **one etalon list** (a registry screen the team agrees is "correct") and measure everything else against it.

Public site Playwright is not enough. For admin P0 lists in the epic, also hunt:

- Title Case column headers consistent with sibling resources (lowercase labels are a fail). A PHPUnit label-case test over all admin tables should stay green (e.g. `AdminTableLabelCaseTest`).
- Wrap budget: emails `break-all` ≤15ch; city ≤30ch; shortest badges stay one line (`min-width: min-content`); long badges wrap; no `whitespace-nowrap` + ellipsis on log codes.
- Stacked headers (`A/B` columns): hunt **header∥cell**: each `<br>` part is one row; a header part must not wrap into an extra row.
- **Glyph parallel (etalon list):** first glyph in the header vs first glyph in the cell, `glyphDx ≤ 2px` (etalon control ≤ 1px). Do **not** compare the cell *box* left — inner padding hides the shift. Live: one Playwright row covering all admin lists (`SM-ADM-ACC-<nn>`). Fail is a visual-QA reject **before PO eye**. The etalon list itself is KEEP (do not edit it unless the epic names it).
- **Tables in full (no chew):** every visual pass must show the whole table — either columns fit, or the wrapper has `overflow-x: auto`. Clipped trailing columns are a reject. Headers: **1 word = 1 line**, **max 3 stacked levels**; letter wrap (`overflow-wrap: anywhere` on a squeezed `th`) is a fail. Helper: a shared `assertTableNotChewed` Playwright helper.
- Overlay hunt on admin cards: labels/values must wrap, not paint over the next field.
- **Typography (ADM-TYPE):** `docs/process/admin-panel-screens.md`. Same `font-family` on sibling list headers; one size+weight per header row; `tabular-nums` on prices/qty. Mixed type on a P0 list → `reject` even if glyphDx is 0.
- **Lifecycle (ADM-LIFE):** visual pass does not replace PHPUnit redirect-URL tests after archive/restore/wipe/cancel.
- Blocking PHPUnit: the admin label-case test and an admin chrome-overflow test.
- Sibling pattern: related-entity links (e.g. order → client) and card-table chrome reused on sibling cards.
- **CMS content lists (ADM-CMS-LIST):** if the wave touches several CMS-like lists (news, pages, menu), screenshot **at least two + one sibling** on the same verdict. Fail when date format, updated-column label, wrap, or row-action height diverges.
- **Illustration honesty:** if the increment ships rasters, run the increment asset checklist (alpha in PNG corners, `sha256` vs the assets doc, format only where named). Geometry-only pass (aspect/`object-fit`/KB) is a **reject**.
- The etalon list stays out unless the epic names it.

Same-class visual bugs reaching PO eye mean this checklist was skipped.

## Vue data-panel sibling density (public site)

Admin chew/glyph is not enough. When the increment cites a **compact / densify** recipe or ships any Vue `RECIPE-DATA-PANEL` table, also hunt **sibling public tables** before PO eye:

| Check | Etalon (your reference table component / recipe id, e.g. `R-<LIST>-TABLE`) | Fail when |
| --- | --- | --- |
| Cell pad | first/last cell wider pad, middle narrower pad (as the recipe says) | uniform padding with a recipe that says «like the etalon» |
| Layout | `table-fixed` + colgroup; **no** overflow-x scrollport | `min-w-full` + `overflow-x-auto` that chews or diverges without a documented reason |
| Rows | shared row component (e.g. `UiTableRow`) | homemade `<tr>` chrome when the etalon uses the shared row |
| Type | body size and thead style **as the mock/recipe** | one-off font-size as the only density trick; leftover thead style when the mock differs |

Sibling tables (cart / orders / lists) that cite the etalon rhythm must not drift: a polish wave that leaves a sibling drifting is a process fail, not «out of epic».

Fill the increment **design verification checklist** (`plans/design-planner/*-po-eye-checklist.md`) on the verdict. Missing hunt → overall `reject`.

## Public site mock pack (required when present)

If the increment cites `plans/design-generator/mockups/` (versioned mock packs), also follow `.cursor/skills/mockup-element-sverka/SKILL.md`.

Fold screenshots + UX-H/UX-CR **without** a per-element inventory are a **reject**. Misses found later by PO (download filenames, mismatched icon plates, extra live headings, thead type, order meta chrome, a **previous-generation icon** in a mock-pack slot) count as process failure of this gate, not «out of scope». Live asset generation must match the mock pack version; a leftover previous-generation asset in a new slot = miss; **wrong-slot asset** = miss; **fix toward the mock**.

Miss classes this gate must catch (see `mockup-element-sverka`): protocol `tel:`/`mailto:` hrefs after click, double/composite focus rings, `display:none` sliders, photo contrast/scrim, empty-form submit, tooltip vs caption, mobile tablist wrap, inline title glue, count labels vs real counts, filled danger confirm, opened destructive dialogs, cookie-banner label. CMS-driven fields (e.g. route/contact HTML) are **FR**: live CMS HTML, not mock-only copy. Unclicked CTA / unopened modal = unscored → `reject`.

## Must not

- Replace `frontend-auditor` structural checks.
- Approve without build + stack evidence.
- Approve a mock-pack increment on page-level «looks similar».

## Role

Human or agent with this skill — **visual QA reviewer** after frontend-auditor.

## References

- `.cursor/skills/qa-e2e-browser-tests/SKILL.md`
- Playwright visual-gate approval packet (project-specific)
- `.cursor/skills/ux-heuristic-audit/SKILL.md`
- `.cursor/skills/mockup-element-sverka/SKILL.md`
