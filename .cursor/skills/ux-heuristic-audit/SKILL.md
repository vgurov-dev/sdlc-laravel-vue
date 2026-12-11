---
name: ux-heuristic-audit
description: Paper-stage UX scoring for design-auditor (and design-generator self-score) — UX-H-01…10 Nielsen heuristics plus UX-CR-01…06 crooked-chrome hunt on the screen recipe. Live chrome measurements (row heights, header∥cell, CTA wrap, chewed tables) moved to ui-probes; live judgment rows sit in visual-qa-gate.
---

# UX Heuristic Audit (paper stage)

## Roles and scope

- `design-auditor`: verdict on spec + screen recipe per P0 surface. `design-generator`: same tables as self-score (not a verdict).
- Scope: P0 public/account surfaces; admin (Filament) task-flow rows may be `n/a` with a one-line reason.
- Not this skill: kit checklist (`design-audit`); measured chrome on the stand (`ui-probes`: row heights, header∥cell, CTA wrap, chewed tables, overflow); live judgment rows (`visual-qa-gate`).

Scale: `2` ok · `1` partial · `0` breaks the task · `n/a` + reason. Score per P0 surface; collapsed `UX-H-01…10 pass` = fail.

### UX-H — task usability (Nielsen, compressed)

| ID | Heuristic | Fail (0) when |
| --- | --- | --- |
| UX-H-01 | Visibility of status | loading/empty/error not visible; silent wait |
| UX-H-02 | Match real world | labels/jargon a end user would not use |
| UX-H-03 | User control | no back/reset/close; input lost on error |
| UX-H-04 | Consistency of pattern | same job uses a different pattern than sibling screen/recipe |
| UX-H-05 | Error prevention | submit enabled on invalid; destructive without confirm |
| UX-H-06 | Recognition not recall | filters/sort hidden; user must remember query/state |
| UX-H-07 | Efficiency | extra step on the frequent path (e.g. list → row → card) |
| UX-H-08 | Hierarchy / minimalism | two equally loud CTAs; no primary action |
| UX-H-09 | Error recovery | error with no next step; content wiped |
| UX-H-10 | Help in context | empty state without an action |

### UX-CR — crooked chrome on the recipe (hunt, not taste)

| ID | Hunt | Fail (0) when |
| --- | --- | --- |
| UX-CR-01 | One primary per region | two+ brand-fill / `UiButton` primary in one toolbar/region |
| UX-CR-02 | Same row, same height | actions in one bar mix heights, baselines, or padding (e.g. h-8 next to h-10) |
| UX-CR-03 | Like looks like like | same chrome (primary / link / icon) maps to different outcome classes (save vs navigate vs destroy) without a label/variant change |
| UX-CR-04 | Sibling pattern | two filters/lists in the epic: one applies on change, the other on submit, with no copy explaining the difference. **Also Vue `RECIPE-DATA-PANEL` tables:** compact list vs cart vs orders with different density (uniform `px-2` vs edge `px-3`/middle `px-1.5`; `min-w-full`+`overflow-x` vs `table-fixed` no scrollport; missing `UiTableRow` when the etalon uses it) **without a recipe reason**. The designated public table recipe is the etalon. **Also admin CMS-content lists:** sibling content lists with a different date oracle, updated label, wrap, or row-action chrome (`ADM-CMS-LIST`). Hunt **before PO eye** (`pipeline.md` Pre-PO-eye consistency pack). |
| UX-CR-05 | Rhythm | sibling cards/rows/sections use unrelated gaps or alignment (staggered left edges) |
| UX-CR-06 | CTA slot | primary action jumps slot vs sibling screen of the same recipe (left vs right, header vs footer) |

Former UX-CR-07 (header∥cell, chewed tables) and UX-CR-08 (icon+label CTA on one line) are measured by `ui-probes` (`tables`, `cta-line`) — no manual score.

## Thresholds (per P0 surface)

- Any applicable `0` → `rejected`.
- UX-H or UX-CR sum < 70% of `2 × applicable count` → `rejected`.
- Every `1` → NB line with the fix (raise to 2).
- Missing tables on new runs (on/after `artifact_gates.effective_at`) → `rejected`; historical notes are grandfathered.

## Must not

- Average a `0` away; approve on "looks fine"; patch the recipe to win the table (auditor does not edit).
