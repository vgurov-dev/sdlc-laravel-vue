# Screen recipe — `<epic>`

Template: `docs/templates/design-generator/screen-recipe.md`  
Skill: `.cursor/skills/design-spec/SKILL.md`  
Catalog: `docs/platform/design-system/recipes/README.md`

| Field | Value |
| --- | --- |
| Epic | `<epic>` |
| Author | `design-generator` (canonical, the only recipe path) |
| Branch | `figma` \| `no-figma` |
| Date | |

## Citation budget (do not exceed)

| Kind | Value |
| --- | --- |
| RECIPE-IDs | |
| KIT-IDs | |
| One concept § (handbook §3) | `docs/platform/design-system/concept/design-concept.md` § |

Do **not** paste token tables or copy catalog sections.

## Region → recipe

`UI-ID` is rendered by the frontend as `data-ui="…"`; `ui-probes`, Playwright and mock comparison key on it.

| UI-ID | Region | UC | RECIPE-ID | KIT-ID | Vue primitive | States | Text budget (max chars / wrap rule) | Forbidden |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `UI-<SCREEN>-<REGION>` | | | | | | initial/loading/empty/error | e.g. title ≤ 60, wraps 2 lines then ellipsis + `title` | `inputClass`, raw hex, `[13px]` |

## Stress-state matrix (input for `ui-probes`)

| Screen / route | 390 | 768 | 1280 | 1440 | empty | 1 item | many | long text | error | Fixture (seeder/factory) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | `StressFixturesSeeder::<state>` |

A state without a fixture is a gap (question to PO / backend), not `n/a`.

## RECIPE-NEW (if any)

| ID | Why no catalog recipe | Promote to platform? |
| --- | --- | --- |
| | | yes/no + path |

## Contracts touchpoints

| Region | Props / `uiState` (from contracts) | Gaps (questions, do not invent) |
| --- | --- | --- |
| | | |

## UX-H + UX-CR self-score (not a verdict)

Per `.cursor/skills/ux-heuristic-audit/SKILL.md`. Generator fills this; `design-auditor` owns the score. Any planned applicable `0` → fix the recipe before handoff. Repeat per P0 surface.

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

## Auditor reject criteria

1. P0 region without RECIPE-ID and Vue primitive
2. Citation of concept § **instead of** a recipe row
3. New controls specified as raw HTML classes
4. Invented Inertia keys
5. Collapsed «all recipes ok»; P0 region without UI-ID or text budget; stress matrix without fixtures
6. New UI run on or after `artifact_gates.effective_at`: missing UX-H/UX-CR tables, collapsed pass, or any applicable `0` (`design-auditor`)
