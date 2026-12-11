# Screen recipe — `<epic>`

Template: `docs/templates/design-generator/screen-recipe.md`  
Skill: `.cursor/skills/design-screen-recipe/SKILL.md`  
Catalog: `docs/platform/design-system/recipes/README.md`

| Field | Value |
| --- | --- |
| Epic | `<epic>` |
| Author | `design-generator` (canonical) — `frontend-designer-coder` only as draft source |
| Branch | `figma` \| `no-figma` |
| Date | |

## Draft absorb

Coder draft path `plans/frontend-designer-coder/screen-recipe.md` is **not** canonical.

| Coder draft | Status |
| --- | --- |
| `plans/frontend-designer-coder/screen-recipe.md` | `Absorbed: … YYYY-MM-DD` / none (no draft) |

## Citation budget (do not exceed)

| Kind | Value |
| --- | --- |
| RECIPE-IDs | |
| KIT-IDs | |
| One concept § (handbook §3) | `docs/platform/design-system/concept/design-concept.md` § |

Do **not** paste token tables or copy catalog sections.

## Region → recipe

| Region | UC | RECIPE-ID | KIT-ID | Vue primitive | States | Forbidden | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | initial/loading/empty/error | `inputClass`, zinc/violet-as-brand | |

## RECIPE-NEW (if any)

| ID | Why no catalog recipe | Promote to platform? |
| --- | --- | --- |
| | | yes/no + path |

## Contracts touchpoints

| Region | Props / `uiState` (from contracts) | Gaps (questions, do not invent) |
| --- | --- | --- |
| | | |

## UX-H + UX-CR self-score (not a verdict)

Per `.cursor/skills/ux-heuristic-audit/SKILL.md`. Coder/generator fills this; `design-auditor` / `visual-qa-reviewer` still own the score. Any planned applicable `0` → fix the recipe before handoff. Repeat per P0 surface.

**Surface:** `<route + state>`

### UX-H

| ID | Score `0` \| `1` \| `2` \| `n/a` | Planned evidence |
| --- | --- | --- |
| UX-H-01 | | |
| UX-H-02 | | |
| UX-H-03 | | |
| UX-H-04 | | |
| UX-H-05 | | |
| UX-H-06 | | |
| UX-H-07 | | |
| UX-H-08 | | |
| UX-H-09 | | |
| UX-H-10 | | |

### UX-CR

| ID | Score `0` \| `1` \| `2` \| `n/a` | Planned evidence |
| --- | --- | --- |
| UX-CR-01 | | |
| UX-CR-02 | | |
| UX-CR-03 | | |
| UX-CR-04 | | |
| UX-CR-05 | | |
| UX-CR-06 | | |
| UX-CR-07 | | |

## Auditor reject criteria

1. P0 region without RECIPE-ID and Vue primitive
2. Citation of concept § **instead of** a recipe row
3. New controls specified as raw HTML classes
4. Invented Inertia keys
5. Collapsed «all recipes ok» / missing absorb of coder draft
6. New UI run on or after `artifact_gates.effective_at`: missing UX-H/UX-CR tables, collapsed pass, or any applicable `0` (`design-auditor`)
