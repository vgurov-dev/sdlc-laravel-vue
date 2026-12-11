---
name: design-screen-recipe
description: Compile Design System + UI kit into a per-surface screen recipe (RECIPE-ID, KIT-ID, Vue primitive, states). Canonical path is plans/design-generator/screen-recipe.md; coder file is draft and must be absorbed. Fail if a P0 region has concept § citation but no recipe row.
---

# Design Screen Recipe

## Role and responsibility

- Roles: `design-planner`, `design-generator`, `design-auditor`, `frontend-designer-coder`, `frontend-planner`, `frontend-generator`, `frontend-auditor`.
- Scope: composition of screens from platform recipes and `Components/UI/*` — **not** inventing tokens or Inertia props.
- Primary quality goal: implementers do not guess which `Ui*` to use.

## When to activate

- Any UI epic producing or consuming `design-spec-no-figma.md`.
- On-demand «нужен экран» via `frontend-designer-coder`.
- Frontend plan before Vue work.

## Mandatory inputs

Start at `docs/platform/design-system/READ_INDEX.md`. Then:

1. Platform recipes: `docs/platform/design-system/recipes/README.md`
2. Kit: `docs/platform/design-system/foundations/components.md` + `src/resources/js/Components/UI/`
3. Chrome IDs: a single registry module in the frontend (e.g. `src/resources/js/lib/chromeKitIds.js`)
4. Surface row: handbook §3 (`design-concept-handbook.md`)
5. Epic UC / REQUIREMENTS
6. Epic spec regions (if already generated)

## Required output

Epic file (**canonical** — this is the only path `design-auditor` / CI accept):

`docs/epic/<epic>/plans/design-generator/screen-recipe.md`

Template: `docs/templates/design-generator/screen-recipe.md`.

`frontend-designer-coder` may **draft** the same table at `docs/epic/<epic>/plans/frontend-designer-coder/screen-recipe.md`. That file is **not** canonical. `design-planner` / `design-generator` must copy it into the generator path and record `Absorbed: plans/frontend-designer-coder/screen-recipe.md` + date. `design-auditor` → `rejected` if the draft exists and the generator file is missing or has no absorb line.

Applies to **new** design-auditor runs on or after the **adoption date** recorded in `docs/process/rules.md` (grandfather). Historical `approved` notes stay valid.

Every **P0** region row must include:

| Field | Rule |
| --- | --- |
| Region | id from epic spec |
| RECIPE-ID | from platform catalog or `RECIPE-NEW-<slug>` |
| KIT-ID | existing `KIT-*` or explicit `n/a` with reason |
| Vue primitive | `UiButton` / `UiInput` / page panel — **not** raw `<button class="bg-brand-700">` |
| States | initial, loading, empty, error (and partial if contract) |
| Tokens | cite shared concept §0 **or** foundations — do not paste full palettes |
| Forbidden | `inputClass` literals, `zinc-*`/`violet-*` as brand on new UI, glass on data panels |

## RECIPE-NEW

If no platform recipe fits:

1. Use `RECIPE-NEW-<slug>` in the epic table.
2. Add a one-paragraph justify + proposed promotion to `docs/platform/design-system/recipes/`.
3. Do **not** silently fork a new visual language. PO promotes to platform recipes.

## Must

- One RECIPE-ID per P0 region (or documented split of subregions).
- Citation budget: RECIPE-ID + KIT-ID + **one** concept § from handbook §3. No token-table copy-paste into the epic.
- Align with contracts when they exist — do not invent props. Flag missing fields as questions, not fake columns.

## Must not

- Treat «cited DC-SRCH-02» as a recipe.
- Put SFC source into the recipe (paths and primitive names only).
- Approve your own recipe (`design-auditor` / `frontend-auditor` own gates).
- Compile Filament/admin (non-goal; handbook §5).

## Auditor mapping

- `design-auditor`: missing canonical `plans/design-generator/screen-recipe.md` P0 row → `rejected`. Coder draft present without absorb line → `rejected`. Collapsed «all recipes ok» without table → `rejected`. UX-H/UX-CR scored in `audit-notes.md` (skill `ux-heuristic-audit`), not as a substitute for recipe rows.
- `frontend-generator`: missing canonical `screen-recipe.md` for UI epic → **stop**. Coder draft is not a substitute.
- `frontend-auditor`: V-LIVE vs **generator** recipe (`.cursor/skills/design-live-consistency/SKILL.md`).

## References

- `.cursor/skills/design-system-delivery/SKILL.md`
- `.cursor/skills/design-concept-compliance/SKILL.md`
- `.cursor/skills/vue-ux-states-checklist/SKILL.md`
- `.cursor/skills/ux-heuristic-audit/SKILL.md`

## Done when

- Canonical `plans/design-generator/screen-recipe.md` has RECIPE-ID + KIT-ID + `Ui*` + states for every P0 region.
- Coder draft is absent **or** the canonical file has an `Absorbed:` line.
- Citation budget is RECIPE-ID + KIT-ID + one handbook §3 § — no token-table paste.
- Filament/admin surfaces were not compiled through this skill (non-goal).
