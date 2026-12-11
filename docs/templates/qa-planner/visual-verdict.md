# Visual verdict — `<epic>`

Template: `docs/templates/qa-planner/visual-verdict.md` · Skill: `.cursor/skills/visual-qa-gate/SKILL.md`

Live file: `docs/epic/<epic>/plans/qa-planner/visual-verdict.md` only. Order is fixed: **probes → baseline → vision**. A red probe forces `reject`; vision cannot overrule it.

| Field | Value |
|-------|-------|
| Epic | |
| Reviewer | visual-qa-reviewer |
| Date | |
| Git SHA | |
| frontend-auditor | approved (date) |

## Step 1 — probes (blocking)

| Check | Command | Result |
|-------|---------|--------|
| Static lint | `python3 scripts/ci/ui-static-lint.py --changed <base>` | exit 0 / findings |
| Live probes | `npx playwright test` (ui-probes) → `test-results/ui-probes-report.json` | N routes × states × viewports, error findings = 0 |

| Probe | Findings | Notes |
|-------|----------|-------|
| headings / overflow / page-scroll / overlap | | |
| links / focus / row-heights / cta-line / tables | | |
| axe (serious, critical, heading-order, page-has-heading-one) | | |

## Step 2 — screenshot baseline

| Route@state@viewport | Diff | Intended? (reason) |
|----------------------|------|--------------------|
| | | |

## Step 3 — vision (second opinion, per UI-ID)

| UI-ID | Mock / recipe ref | Stand screenshot | Score `match\|drift\|miss\|extra\|n/a-logic-fr\|n/a-data` | Evidence (measure / click) |
|-------|-------------------|------------------|------------------|-----------------------------|
| | | | | |

Mock pack present → the element inventory (E-HEAD, E-THEAD, E-ICON, E-FILE, E-META, E-CTA, E-FOCUS, E-MOTION, E-ALT, E-EXTRA) is written **before** opening live; every labeled element has a row. `n/a-data` names the fixture tried.

### Live judgment rows

| ID | Score `0\|1\|2\|n/a` | Evidence |
|----|-------|----------|
| UX-CR-01 one primary per region | | |
| UX-CR-03 same look ≠ same behavior | | |
| UX-CR-04 sibling pattern | | |
| UX-CR-06 CTA slot | | |
| Destructive dialogs opened / empty submit stays | | |

## Overall

| Verdict | consistent / minor_drift / reject |
|---------|-----------------------------------|
| NB items | |
| Waivers | |

## Handoff

- `consistent` / `minor_drift` → qa-auditor
- `reject` → frontend-generator or design triad
