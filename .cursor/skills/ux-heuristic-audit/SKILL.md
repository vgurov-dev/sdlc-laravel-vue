---
name: ux-heuristic-audit
description: Score UI/UX quality (Nielsen heuristics) plus crooked-chrome hunt (misaligned actions, mixed button hierarchy, same look ≠ same behavior). Use for frontend-designer-coder self-check, design-auditor on spec/recipe, and visual-qa-reviewer on live screenshots. Not a substitute for 35-pt kit or V-LIVE. Admin-panel list chrome (Title Case, wrap, badges) is in scope; a PHPUnit admin label-case test is the blocking label gate.
---

# UX Heuristic Audit

## Role and responsibility

- Roles: `frontend-designer-coder` (self-score, **not** a verdict), `design-auditor` (spec/recipe), `visual-qa-reviewer` (live screenshots).
- Scope: P0 public site / account surfaces **and admin-panel list/card chrome** (labels, wrap, badges, sibling links). Vue `Ui*` kit scoring stays n/a for server-rendered admin panels (Filament).
- Primary quality goal: catch **bad task UX** and **crooked chrome** that kit-checklists miss (35-pt and V-LIVE still required).

## When to activate

- UI epic with `screen:*` / `src/resources/js/**`.
- `design-auditor` after recipe exists.
- `visual-qa-reviewer` when writing `visual-verdict.md`.
- Skip: bootstrap, design skipped, non-UI.
- **Admin-panel (Filament) lists and cards are in scope for UX-H-04 and UX-CR** (Title Case headers vs sibling resources, wrap vs overlay, short badges one line / long wrap, stacked slash headers **1:1 with cell lines**, missing sibling links). Do not treat the admin panel as n/a for chrome consistency. Task-flow Nielsen rows may still be n/a with a one-line reason. Blocking gates: PHPUnit admin label-case + chrome-overflow tests — PO eye is not the first catch. The etalon list stays out unless the epic names it.

## Not this skill

- 35-pt tokens/layout (`design-consistency-audit`) — kit match.
- V-LIVE (`design-live-consistency`) — `Ui*` in the diff.
- WCAG full audit (`vue-a11y-patterns`) — this pack only hunts obvious control a11y via UX-H-01/09.

## Two tables (always both on P0 UI)

Score **per P0 surface** (route + state). Collapsed `UX-H-01…10 pass` → treat as fail; re-score.

Scale: `2` ok · `1` partial · `0` breaks the task · `n/a` + one-line reason.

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

### UX-CR — crooked chrome (hunt, not taste)

These are the defects the PO currently finds by hand: **кнопки на разных уровнях, разное поведение у одинаковых контролов**.

| ID | Hunt | Fail (0) when |
| --- | --- | --- |
| UX-CR-01 | One primary per region | two+ brand-fill / `UiButton` primary in one toolbar/region |
| UX-CR-02 | Same row, same height | actions in one bar mix heights, baselines, or padding (e.g. h-8 next to h-10) |
| UX-CR-03 | Like looks like like | same chrome (primary / link / icon) maps to different outcome classes (save vs navigate vs destroy) without a label/variant change |
| UX-CR-04 | Sibling pattern | two filters/lists in the epic: one applies on change, the other on submit, with no copy explaining the difference. **Also Vue `RECIPE-DATA-PANEL` tables:** compact list vs cart vs orders with different density (uniform `px-2` vs edge `px-3`/middle `px-1.5`; `min-w-full`+`overflow-x` vs `table-fixed` no scrollport; missing `UiTableRow` when the etalon uses it) **without a recipe reason**. The designated public table recipe is the etalon. **Also admin CMS-content lists:** sibling content lists with a different date oracle, updated label, wrap, or row-action chrome (`ADM-CMS-LIST`). Hunt **before PO eye** (`pipeline.md` Pre-PO-eye consistency pack). |
| UX-CR-05 | Rhythm | sibling cards/rows/sections use unrelated gaps or alignment (staggered left edges) |
| UX-CR-06 | CTA slot | primary action jumps slot vs sibling screen of the same recipe (left vs right, header vs footer) |
| UX-CR-07 | Header∥cell | stacked/`<br>` column: header line count ≠ cell line count, a header part wraps into an extra row, **or first-glyph left edges differ by more than 2px** (the designated etalon list = 0px). Measure **glyphs**, not the cell box left — inner padding hides a cell shift. Single-value cells with a stacked width header (`ID`/`клиента`) are OK. Also fail when a table is **chewed** (trailing columns clipped, no `overflow-x`) or a header **letter-wraps** (1 word must stay 1 line; max 3 stacked levels). etalon KEEP |
| UX-CR-08 | Icon+label CTA | Primary/secondary with an icon: icon and label **one line**, same as mock (`inline-flex` + `whitespace-nowrap`). Fail when the glyph sits **above** the words («Найти», «В корзину») or the label wraps inside the chip |

**How to hunt UX-CR (live):** screenshot the action row and one sibling screen; count primary fills; compare heights; click two controls that look the same. For admin lists, screenshot thead+first row: count header lines vs cell `<br>` lines (UX-CR-07); a stacked part that wraps is a fail; **glyphDx > 2px vs the etalon is a fail** (a Playwright row, not a box-left check). Confirm the last column is fully in the table or the wrapper scrolls (`assertTableNotChewed`). Spec/recipe hunt: count planned primaries in the region table; flag two `KIT-BTN-PRIMARY` in one region.

**Fonts are not UX-CR-07.** Hunt ADM-TYPE (`docs/process/admin-panel-screens.md`) as a separate visual-qa reject: mixed `font-family` / one-off header size on sibling admin lists.

## Thresholds (P0 surface)

- Any applicable `0` → pipeline `rejected` (design-auditor) or visual score `reject` (visual-qa).
- UX-H: among applicable IDs, sum &lt; 70% of `2 × count` → same fail (e.g. 10 applicable → sum &lt; 14).
- UX-CR: among applicable IDs, sum &lt; 70% of `2 × count` → same fail (e.g. 7 applicable → sum &lt; 10).
- `1` scores → NB list with a one-line fix (raise to 2), not a silent pass.
- Historical `approved` notes **without** these tables stay valid (grandfathered at process-adoption date). **New** design-auditor / visual-qa runs on UI after that date: missing table → `rejected` / `reject`.

`frontend-designer-coder` fills the same tables on the recipe as **self-score**. That is not a verdict.

## Must

- Per-ID scores + one-line evidence (region, screenshot path, or recipe row).
- Keep 35-pt and V-LIVE; do not replace them with UX-H.
- Fail closed: no `approved` on «looks fine».

## Must not

- Average a 0 away with high scores on other IDs.
- Invent new tokens or Vue to «win» the table (auditor does not patch).
- Skip admin **task-flow** rows without reason; admin **chrome consistency** is in scope: Title Case, wrap vs overlay, `whitespace-nowrap` clipping codes/badges, slash headers that stay one long line **or that wrap a stacked part so header and cell are no longer parallel**, card labels overlapping inputs. The etalon list is KEEP unless named.
- Add a new `domains[]` stage.

## Done when

- Both tables exist for every P0 surface in scope (or n/a with reason).
- Thresholds applied; NB list for every `1`.
- Evidence links resolve (recipe row and/or screenshot).

## References

- `.cursor/skills/design-consistency-audit/SKILL.md` (kit)
- `.cursor/skills/design-live-consistency/SKILL.md` (impl kit)
- `.cursor/skills/visual-qa-gate/SKILL.md` (screenshots)
- Nielsen: 10 usability heuristics (industry default; this pack is the repo mapping)
