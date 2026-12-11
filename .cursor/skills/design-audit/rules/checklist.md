# Design consistency checklist (design-auditor)

Use with `.cursor/skills/design-audit/SKILL.md`. Compare against **screen-recipe rows** + `docs/platform/design-system/`, not only REQUIREMENTS prose.

**Do not collapse** scores (`V-01…V-10 pass` is a fail of this checklist — score each ID). Live UI is **not** this list: deterministic checks run in `ui-probes`, vision comparison in `visual-qa-gate`.

## Visual (10)

| # | Check | Pass criteria |
|---|-------|----------------|
| V-01 | Primary color | `brand-700` / `<brand-hex>` (your primary token), not an off-brand accent as primary |
| V-02 | Neutrals | `slate` scale on new surfaces |
| V-03 | Semantic success | emerald/success tokens for success states |
| V-04 | Semantic error | red-700 / `--color-error` for errors |
| V-05 | Semantic warning | amber for warnings, not brand |
| V-06 | Button primary | `rounded-lg`, h-10, brand fill |
| V-07 | Button secondary | border slate-300, white bg |
| V-08 | Badge/status | brand-50 wash or semantic variant |
| V-09 | Link style | `text-brand-700`, underline on hover |
| V-10 | Legacy accent drift | **New** UI: no `violet-*` as brand. **Touched legacy** (pre-kit screens/layouts): flag `minor_drift` + migration ticket — not silent pass |

## Layout (8)

| # | Check | Pass criteria |
|---|-------|----------------|
| L-01 | Page background | `bg-slate-50` or white sections per concept |
| L-02 | Card radius | `rounded-lg` or `--radius-card` for hero cards |
| L-03 | Section spacing | consistent `space-y-*` per template |
| L-04 | Grid filters | md:grid-cols for filter forms |
| L-05 | Shell alignment | content within AppLayout max-width |
| L-06 | Table header | uppercase xs slate-500 |
| L-07 | Sticky regions | documented if used |
| L-08 | Filter panel | desktop sidebar / mobile pattern documented |

## States (8)

| # | Check | Pass criteria |
|---|-------|----------------|
| S-01 | initial | documented per P0 region |
| S-02 | loading | spinner/disabled inputs per contract |
| S-03 | empty | EmptyState or equivalent |
| S-04 | error | inline + banner; validation ≠ uiState error |
| S-05 | success | happy path visible state |
| S-06 | partial | preserve previous results if UC-007 |
| S-07 | disabled | buttons/inputs during loading |
| S-08 | uiState enum | matches contracts when applicable |

## Accessibility (6)

| # | Check | Pass criteria |
|---|-------|----------------|
| A-01 | Form labels | visible labels or aria-label |
| A-02 | aria-invalid | on fields with errors |
| A-03 | aria-live | polling/status regions |
| A-04 | Modal focus | trap + Escape documented |
| A-05 | Icon buttons | aria-label |
| A-06 | Landmark regions | search `role=search`, results region |

## Responsive (5)

| # | Check | Pass criteria |
|---|-------|----------------|
| R-01 | Mobile nav | shell pattern per concept |
| R-02 | Filter collapse | mobile drawer/stack |
| R-03 | Table overflow | scroll or card fallback |
| R-04 | Touch targets | min ~40px interactive |
| R-05 | Typography scale | no overflow on sm viewport |

## Traceability (5)

| # | Check | Pass criteria |
|---|-------|----------------|
| T-01 | UC matrix | every P0 UC → region |
| T-02 | Concept § cited | per surface in spec |
| T-03 | DC-* IDs | handbook §3 map |
| T-04 | Design System ref | link to platform/design-system |
| T-05 | Contracts alignment | no invented props |

## Verdict mapping

| Outcome | When |
|---------|------|
| `consistent` | All P0 checks pass; P1 gaps listed as NB |
| `minor_drift` | ≤3 NB items, no P0 fail; migration note |
| `reject` | Any P0 fail or >3 unresolved NB without waiver |

Record in `audit-notes.md` **Design consistency** section with frame/screenshot links.
