---
name: design-spec-quality-gate
description: Design auditor and planner gate for spec completeness — regions, states, tokens, responsive, interactions, UC traceability. Fail closed before contracts/frontend when design is in scope.
---

# Design Spec Quality Gate

## Trigger

Activate during `design-planner`, `design-generator`, and `design-auditor` execution.

## Target roles

- `design-planner`
- `design-generator`
- `design-auditor`

## Workflow (auditor)

1. Confirm branch (`figma` | `no-figma`) documented in planner output.
2. Run **DC-AUD on spec** (handbook §7 adapted for documents):
   - DC-AUD-01: citation budget — RECIPE-ID + KIT-ID + **one** concept § per surface (not a bare catalog link)
   - DC-AUD-02: brand/slate tokens, no violet/amber-as-primary on new surfaces
   - DC-AUD-03: P0 states (`empty`, `loading`, `error`) defined per interactive region
   - DC-AUD-04: responsive/collapse rules for P0 layouts
   - DC-AUD-05: interaction notes (focus, disabled, transitions) for forms/filters
   - DC-AUD-06: UC traceability table complete for P0
3. Confirm canonical `plans/design-generator/screen-recipe.md` exists and every P0 region has a recipe row (`design-screen-recipe`). Coder draft at `plans/frontend-designer-coder/screen-recipe.md` is **not** sufficient; if it exists, the generator file must include an `Absorbed:` line.
4. Confirm 35-pt checklist is **per row** (collapsed `V-01…V-10 pass` → `rejected`).
5. Figma branch: `figma-kit-map.md` node-ids for P0 frames.
6. Cross-check REQUIREMENTS.md + use-cases — no requirement drift.
7. Verify handoff `evidence_links` resolve.
8. Verdict: `approved` | `rejected` | `blocked`.

## Workflow (planner/generator)

- Use checklist from `design-system-delivery` before handoff.
- Generator must not omit § references or state tables flagged in planner reject criteria.

## Must

- Record **Design concept** section in `audit-notes.md` (spec-level DC-AUD).
- Reject when P0 UC lacks region, required state, **or recipe row**.
- Reject when spec contradicts approved contracts without PO note.

## Must not

- `approved` on happy-path-only specs.
- `approved` when `design-concept.md` § missing for new surfaces.
- `approved` when P0 regions lack canonical `plans/design-generator/screen-recipe.md` rows, or when a coder draft exists without an absorb line.
- Patch generator artifacts — verdict + gap list only.

## Borderline cases

- Pure API / batch epic with `scope_overrides.design: skipped` → gate n/a.
- Figma branch: pixel specs optional; regions/states/tokens still mandatory in docs.

## Failure / blocked response

- Missing spec artifact → `blocked`.
- P0 state gap → `rejected` with UC-ID list.
- Product conflict → `blocked` for orchestrator / PO.

## References

- `.cursor/skills/design-concept-compliance/SKILL.md`
- `.cursor/skills/design-system-delivery/SKILL.md`
- `docs/process/templates/audit-notes.md`
