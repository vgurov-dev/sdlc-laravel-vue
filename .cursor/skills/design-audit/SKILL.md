---
name: design-audit
description: design-auditor gate on paper (spec, recipe, mockups) — completeness (DC-AUD), per-row kit consistency checklist and UX heuristics. Fail closed before contracts/frontend. Live UI is not this skill (ui-probes, visual-qa-gate).
---

# Design Audit (paper gate)

Merged from `design-spec-quality-gate` + `design-consistency-audit`. Live UI checks moved to `ui-probes` (deterministic) and `visual-qa-gate` (vision second opinion).

## Roles

- Verdict: `design-auditor`. Self-check before handoff: `design-planner`, `design-generator`.

## Workflow (auditor)

1. Artifacts exist at canonical paths (`design-spec` skill). Missing spec or recipe for UI scope → `blocked`.
2. **DC-AUD-01…06** in `audit-notes.md` (citation budget, tokens, P0 states, responsive, interactions, UC traceability).
3. **Checklist** `.cursor/skills/design-audit/rules/checklist.md` — score each P0 row `pass|fail|n/a + reason`. Collapsed ranges (`V-01…V-10 pass`) are a fail of the section.
4. **Recipe rows**: every P0 region has UI-ID + RECIPE-ID + KIT-ID + `Ui*` + states + text budget. Stress-state matrix present with fixture names.
5. **UX-H-01…10 and UX-CR-01…06** on the recipe (`ux-heuristic-audit`).
6. Cross-check REQUIREMENTS + use-cases (no drift) and approved contracts (no invented props).
7. Verdict `approved | rejected | blocked`; gap list only — never patch generator artifacts.

## Verdict mapping

| Checklist | UX tables | Pipeline verdict |
| --- | --- | --- |
| all P0 pass | pass thresholds | `approved` |
| ≤3 NB, no P0 fail | pass | `approved` + NB list (or `rejected` if PO requires zero drift) |
| any P0 fail / missing recipe row / missing UI-ID | — | `rejected` |
| — | any applicable `0` or < 70% | `rejected` |

## Must not

- Approve on REQUIREMENTS prose alone, on happy-path-only specs, or with a concept § instead of recipe rows.
- Open a browser to judge pixels (that is `visual-qa-reviewer` after `ui-probes`).

## Borderline

- `scope_overrides.design: skipped` (pure API/batch) → gate n/a.
- Figma branch: pixel specs optional; regions/states/recipe still mandatory in docs.
