---
name: design-spec
description: Design planner/generator delivery — epic design spec (regions, states, responsive, interactions) plus the canonical screen recipe (UI-ID, RECIPE-ID, KIT-ID, Ui* primitive) and the stress-state matrix that ui-probes later executes. Use when producing or consuming plans/design-generator/*.
---

# Design Spec (spec + screen recipe)

Merged from `design-system-delivery` + `design-screen-recipe`. One skill, one canonical output set.

## Roles

- Writes: `design-planner` (plan, branch, stress matrix), `design-generator` (spec + recipe + mockups).
- Reads: `frontend-planner`, `frontend-generator`, `frontend-auditor`, `visual-qa-reviewer`, `qa-planner`.
- Not this skill: verdicts (`design-audit`), live checks (`ui-probes`, `visual-qa-gate`).

## Inputs (stop and list gaps if REQUIREMENTS or UC index is missing)

1. `docs/platform/design-system/READ_INDEX.md` first — do not open every SSOT file.
2. Epic `REQUIREMENTS.md`, `traceability/use-cases.md` (`UC-*`, `screen:*`), architecture constraints.
3. Visual SSOT `docs/epic/shared/ux-ui/design-concept.md`; recipes `docs/platform/design-system/recipes/`; kit `Components/UI/*`; handbook §3 row for the surface.
4. Approved contracts when they exist — never invent props/routes (flag as questions).

## Outputs (canonical paths — the only ones auditors and CI accept)

| File | Content |
| --- | --- |
| `plans/design-generator/design-spec-no-figma.md` (or Figma branch `figma-kit-map.md`) | regions, state machine, responsive, interactions, UC traceability |
| `plans/design-generator/screen-recipe.md` | template `docs/templates/design-generator/screen-recipe.md` |
| `plans/design-generator/mockups/<vN>/` (optional) | mock pack; every labeled element carries its UI-ID |

## Screen recipe rows (every P0 region)

| Field | Rule |
| --- | --- |
| UI-ID | `UI-<SCREEN>-<REGION>[-<ELEMENT>]`; frontend renders it as `data-ui="…"` — probes, Playwright and mock comparison key on it |
| RECIPE-ID | platform recipe or `RECIPE-NEW-<slug>` (+ one-paragraph justification, PO promotes) |
| KIT-ID / Vue primitive | `KIT-*` + `Ui*`; never raw `<button class="bg-…">`; `n/a` needs a reason |
| States | initial, loading, empty, error (+ partial / success when the contract has them) |
| Tokens | cite concept §0 or foundations by reference — never paste palettes |
| Text budget | max chars per label/title; wrap or truncate rule (feeds the long-text probe) |

Citation budget: RECIPE-ID + KIT-ID + **one** handbook §3 concept §. A concept § citation is not a recipe.

## Stress-state matrix (feeds `ui-probes`)

For every P0 screen the plan lists the matrix the probes will execute:

- Viewports: 390, 768, 1280, 1440.
- Data states: empty, 1 item, many (pagination boundary), **long text** (longest realistic string + 1 unbroken 60-char token), error.
- Fixture source: seeder/factory name that produces each state (e.g. `StressFixturesSeeder`). A state without a fixture is a gap, not `n/a`.

## Workflow

1. Identify every `UI-SCREEN` / `screen:*` in scope; choose branch `figma` | `no-figma` with rationale.
2. Per surface: regions, recipe rows, states, responsive collapse, interactions (focus order, keyboard, disabled, preserve previous results).
3. Map every P0 UC to region + state + recipe row (traceability table).
4. Fill the stress matrix and UX-H self-score (`ux-heuristic-audit`) — self-score is not a verdict.
5. Handoff to `design-auditor`; never self-approve.

## Must not

- Invent routes, props, API fields or tokens; fork a second visual language.
- Ship P0 interactive surfaces without empty/loading/error, or UI P0 regions without recipe rows and UI-IDs.
- Put SFC source into the recipe; compile Filament/admin through this skill (admin is handled by backend + `design-concept-compliance` rule).
