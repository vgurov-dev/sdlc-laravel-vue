---
name: design-consistency-audit
description: Design auditor gate comparing specs and Figma to platform Design System — 35-point visual/layout/states/a11y/responsive checklist. Verdict consistent|minor_drift|reject.
---

# Design Consistency Audit

## Trigger

Activate for `design-auditor` on every UI epic. Complements `design-spec-quality-gate` and `design-concept-compliance`.

## Target roles

- `design-auditor` (mandatory when design in scope)
- `design-planner` / `design-generator` (self-check before handoff)

## SSOT

- `docs/epic/shared/ux-ui/design-concept.md`
- `docs/platform/design-system/README.md`
- Epic `design-spec-no-figma.md` or Figma Foundations + UI Kit
- Epic **canonical** `plans/design-generator/screen-recipe.md` (coder draft is not this path)
- `docs/platform/design-system/recipes/`
- `docs/platform/design-system/concept/design-concept.md`

## Workflow

1. Open checklist: `.cursor/skills/design-consistency-audit/rules/checklist.md` (35 items).
2. Score **each** P0 row: pass | fail | n/a **with a one-line reason**. Collapsed `V-01…V-10 pass` → treat as **fail** (re-score) on auditor runs dated **on or after the date this rule was adopted in the project** (record it in `docs/process/rules.md` grandfather). Do not reopen historical `approved` notes from before that date.
3. Compare against **recipe rows** + Design System — not only REQUIREMENTS prose or a concept § citation.
4. Attach Figma frame links or screenshot paths for sampled surfaces when available (still spec-level; live UI is V-LIVE).
5. Assign 35-pt verdict:

| Verdict | Meaning |
|---------|---------|
| `consistent` | P0 pass; NB items documented |
| `minor_drift` | ≤3 NB, no P0 fail; tracked migration |
| `reject` | P0 fail or unresolved drift |

6. **Also** run `.cursor/skills/ux-heuristic-audit/SKILL.md` (UX-H + UX-CR) on every P0 surface. 35-pt is **kit match**; UX-H/CR is **task UX + crooked chrome** (two primaries, mixed button heights, same look ≠ same behavior). Do not collapse either pack. Any applicable UX-H/CR `0` or missing tables on new UI runs (on or after `artifact_gates.effective_at`) → pipeline `rejected`, even if 35-pt is `consistent`.

Map 35-pt to pipeline auditor verdict (after UX-H/CR thresholds):

- `consistent` → `approved` only if UX-H/CR also pass
- `minor_drift` → `approved` with NB section (or `rejected` if PO requires zero drift) only if UX-H/CR also pass
- `reject` → `rejected`

## Must

- Record **Design consistency** section in `audit-notes.md` with **per-row** scores.
- Record **UX-H + UX-CR** tables on the same notes (skill `ux-heuristic-audit`).
- Link to Design System doc version + `screen-recipe.md`.
- Single entry design triad: branch `figma` | `no-figma` only — no separate figma-designer role.

## Must not

- Approve on REQUIREMENTS alone without Design System check.
- `approved` when P0 state rows missing in spec.
- `approved` when the 35-pt table is collapsed into a single “pass” line.
- Treat UX-H/CR as a substitute for 35-pt (or the reverse).

## References

- `.cursor/skills/design-system-delivery/SKILL.md`
- `.cursor/skills/design-screen-recipe/SKILL.md`
- `.cursor/skills/ux-heuristic-audit/SKILL.md`
- `docs/platform/design-system/figma-gaps-search-page.md`
