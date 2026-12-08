---
name: design-system-delivery
description: Deliver design artifacts from approved requirements with regions, states, tokens, responsive, and interaction notes. Use for design-planner/generator when producing figma or no-figma specs per docs/process/pipeline.md.
---

# Design System Delivery

## Role and responsibility

- Roles: `design-planner`, `design-generator`.
- Scope: visual/UX specification — **not** Vue/PHP implementation.
- Primary quality goals: complete surface coverage, traceable states, implementable without guesswork.

## Mandatory source of truth

Write design artifacts **only** from:

- `docs/epic/<epic>/REQUIREMENTS.md`
- `docs/epic/<epic>/traceability/use-cases.md` (`UC-*`, `screen:*` meta)
- `docs/epic/<epic>/plans/architecture-generator/architecture.md` (constraints)
- Visual SSOT (triad): `docs/epic/shared/ux-ui/design-concept.md`
- Surface catalog: `docs/platform/design-system/concept/design-concept.md`
- Formation / freeze process: `docs/platform/design-system/concept/design-concept-formation-guide.md`
- Platform Design System: `docs/platform/design-system/README.md`
- Dev handbook: `docs/platform/design-system/concept/design-concept-handbook.md`
- Recipes: `docs/platform/design-system/recipes/README.md`
- Read index: `docs/platform/design-system/READ_INDEX.md`

Epic behavior (feature-specific, derived from concept): `docs/epic/<epic>/plans/design-generator/design-spec-no-figma.md`  
Epic composition: `docs/epic/<epic>/plans/design-generator/screen-recipe.md`

If REQUIREMENTS or UC index is missing, **stop** and list gaps.

## Required workflow

1. Read UC index and identify every `UI-SCREEN` / `screen:*` surface in epic scope.
2. Choose branch: `figma` or `no-figma` — record in planner output with rationale.
3. For each surface document:
   - **Regions** (layout zones, not invented chrome)
   - **Screen recipe** — `plans/design-generator/screen-recipe.md`: RECIPE-ID, KIT-ID, `Ui*` primitive, states (skill `design-screen-recipe`)
   - **States**: `initial`, `loading`, `empty`, `error`, `success`, `partial` (when applicable)
   - **Tokens**: cite shared `docs/epic/shared/ux-ui/design-concept.md` + **one** platform catalog § (handbook §3) + DC-* IDs — **do not** copy token tables into the epic
   - **Responsive**: breakpoints / collapse rules (mobile nav, table → cards, etc.)
   - **Interactions**: focus order, keyboard, transitions, preserve-previous-results, disabled rules
   - **Alive-in-DS**: mark which regions are info-blocks / icon affordances (toasts, empty, filters chrome) vs plain prose — stay in `Ui*` / Patterns
4. Map every P0 UC to at least one region/state **and** recipe row (traceability table).
5. Figma branch: also `figma-kit-map.md` (node-id → KIT-ID → Vue).
6. Handoff to `design-auditor` with evidence links — do not self-approve.

## Figma branch

- Follow `docs/templates/design-planner/plan-design.md`.
- Single-file policy; node-id per UC frame.
- Figma complements docs; does not replace `design-spec-no-figma.md` for no-figma epics.

## No-figma branch

- Follow `docs/templates/design-planner/plan-design-no-figma.md`.
- Output: `plans/design-generator/design-spec-no-figma.md` with region inventory + state machine tables **and** `screen-recipe.md`.

## Must

- Start at `docs/platform/design-system/READ_INDEX.md`.
- Cite concept § and DC-* IDs per surface **and** RECIPE-ID + KIT-ID (citation budget).
- Label P1 surfaces explicitly; do not drop P0.
- Record non-goals (surfaces owned by other epics).
- Align with approved contracts when they exist — escalate conflicts to PO.

## Must not

- Invent routes, props, or API fields (contracts domain owns data shape).
- Approve visual baseline from legacy prototypes over `design-concept.md`.
- Ship spec without empty/loading/error for P0 interactive surfaces.
- Ship spec without `screen-recipe.md` for UI P0 regions.
- Treat a concept § citation as a kit recipe.

## References

- `docs/process/pipeline.md`
- `.cursor/skills/design-concept-compliance/SKILL.md`
- `docs/templates/design-planner/plan-design-no-figma.md`
