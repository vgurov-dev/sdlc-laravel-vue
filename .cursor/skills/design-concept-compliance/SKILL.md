---
name: design-concept-compliance
description: Mandatory visual/UX compliance with platform design concept for Vue/Inertia and Filament admin. Use when implementing or auditing any UI in src/resources/js or app/Filament. Start at READ_INDEX; citation budget is recipe + kit + one concept §.
---

# Design Concept Compliance

**Start:** `docs/platform/design-system/READ_INDEX.md` — do not open every SSOT file by default.

**Roles:** `design-planner` / `design-generator` / `design-auditor`, `frontend-designer-coder`, `frontend-generator` / `frontend-auditor`, `backend-generator` / `backend-auditor` (Filament).

## SSOT

| Layer | Document | Wins on |
| --- | --- | --- |
| Read index | `docs/platform/design-system/READ_INDEX.md` | what to open |
| Visual / UX (triad SSOT) | `docs/epic/shared/ux-ui/design-concept.md` | tokens, tone, P0 |
| Surface catalog (wireframes, DC-*) | `docs/platform/design-system/concept/design-concept.md` | wireframes |
| Recipes (composition) | `docs/platform/design-system/recipes/` | which `Ui*` to mount |
| Formation / freeze | `docs/platform/design-system/concept/design-concept-formation-guide.md` | how to write concept |
| Dev examples + file map | `docs/platform/design-system/concept/design-concept-handbook.md` | §3 map, §4 Ui* examples |
| Behavior (per epic) | `docs/epic/<epic>/plans/design-generator/design-spec-no-figma.md` | regions |
| Screen recipe (per epic) | `docs/epic/<epic>/plans/design-generator/screen-recipe.md` | RECIPE-ID / KIT-ID |
| Visual QA (per epic) | `docs/epic/<epic>/plans/qa-planner/visual-verdict.md` | post-impl scores |
| Data shape | `docs/epic/<epic>/plans/contracts-generator/` | props |

**Rule:** contracts win on data; **shared concept** wins on visual tokens/P0; platform catalog wins on surface wireframes; **recipes** win on Vue primitive; epic spec wins on regions/behavior. Conflict → escalate PO.

**Do not cite** concept copies inside epic folders (`docs/epic/<epic>/plans/design-generator/design-concept*`) — archived stubs only.

## Citation budget (new UI)

Handoff / PR / DC-AUD-01 **pass** requires:

1. `RECIPE-ID` + `KIT-ID` (or chrome inventory id)
2. **One** concept § from handbook §3 for that surface
3. Epic region id

Bare «see design-concept.md» without recipe **fails** DC-AUD-01. Do not paste token tables into epics.

## When to activate

- `design-planner` / `design-generator` / `design-auditor` — epic spec derived from platform concept
- `frontend-designer-coder` — entry window
- `frontend-generator` / `frontend-auditor` — any `src/resources/js/**` change
- `backend-generator` / `backend-auditor` — any `app/Filament/**`, `AdminPanelProvider`, admin Livewire views
- Human developers — before PR for UI work

## Workflow (generator)

1. READ_INDEX → handbook §3 **one row** → recipe catalog → epic `screen-recipe.md` + `design-spec-no-figma.md`.
2. Shared concept §0 only if tokens are in doubt (do not also dump foundations).
3. Implement using handbook §4 (**`Ui*` only** on new UI) or §5 (Filament).
4. PR: handbook §6 + citation budget.

## Workflow (auditor)

1. Confirm citation budget (recipe + kit + one § + DC-* as applicable).
2. Run handbook §7 (DC-AUD-01…06) in `audit-notes.md`.
3. `design-auditor`: spec/recipe only. `frontend-auditor`: also V-LIVE (`design-live-consistency`) and browser/HTTP when runtime applies.
4. Admin panel provider in diff (Filament `AdminPanelProvider`): `primary` = `<brand-hex>`, not the framework default color.
5. Fail closed: missing recipe/§ or token drift on **new** UI → `blocked` / `rejected` per role.

## Alive UI (within DS)

PO bar for public site chrome: **kit-correct is not enough** if the surface reads as flat text. Stay inside shared concept + `Ui*` / Patterns — do not invent a second visual system.

Prefer, when the region carries status, guidance, or empty/error meaning:

- **Info blocks** — `AlertBanner`, `UiEmptyState`, bordered summary strips, labeled `dl` rows — over orphan paragraphs
- **Icons** — kit SVG affordances on toasts, empty states, view toggles, primary chrome actions (not emoji, not decorative icon salads)
- **Hierarchy** — one clear title + one supporting line; secondary meta in quieter slate, not competing headlines
- **Density** — RU copy with concrete next step («Вы можете…») for errors/toasts; avoid log-style English stubs

Auditors: flat prose where a Pattern exists → `minor_drift` (or `reject` on P0 empty/error if no icon/block at all).

## Must

- Stay inside citation budget.
- Epic spec must trace to shared + platform catalog (not replace them) and to recipes (not replace kit).
- Use `brand-700` / slate tokens (handbook §2).
- Verify states per epic spec **and** recipe.
- Apply **Alive UI** for new/changed public site regions (info blocks + icons in-kit).

## Must not

- Link process artifacts to copies of the concept inside an epic folder (stubs/archives).
- Approve DC-AUD-01 on a catalog link without RECIPE-ID for new interactive UI.
- Invent UI regions not in concept + epic spec + recipe.
- «Оживить» via purple glow, emoji clusters, or off-kit card chrome.

## CI helper

`bash scripts/ci/check-design-tokens-drift.sh`

## References

- `docs/platform/design-system/README.md`
- `docs/process/templates/audit-notes.md`
- `.cursor/skills/design-screen-recipe/SKILL.md`
