---
name: visual-qa-gate
description: visual-qa-reviewer procedure after frontend-auditor — ui-probes first (blocking), then screenshot baseline diff, then vision comparison of stand vs mockup per UI-ID as a second opinion. Writes docs/modules/<module>/increments/<NNN>/verdicts.yaml. Required on standard/critical UI. A red probe forces reject.
---

# Visual QA Gate

Merged with `design-live-consistency` (V-LIVE) and `mockup-element-sverka`. Order is fixed: **deterministic → baseline → vision**.

## Prerequisites

- `frontend-auditor` → `approved`; compose stand up; `npm run build`; stress seeder applied.
- Lanes `standard`/`critical` with UI in play: verdict file is a hard artifact gate (`config.yaml` `visual-verdict`); missing file → qa-auditor `blocked`. Lane `fast`: optional.

## Step 1 — probes (blocking)

1. `ui-static-lint.py --changed <base>` and the live `ui-probes` suite on every P0 route × state × viewport (`ui-probes` skill).
2. Copy the summary into the verdict (counts per probe, path to `ui-probes-report.json`).
3. Any error finding → overall `reject`, gap list to `frontend-generator`. Do **not** continue to vision to "balance" it.

## Step 2 — screenshot baseline

`UI_PROBES_SCREENSHOTS=1` run. Diff above threshold on a P0 route → inspect: intended (update baseline in the PR with a one-line reason) or drift (`reject`).

## Step 3 — vision second opinion (judgment only)

For each P0 surface compare pairs **stand screenshot ↔ mock/recipe** keyed by UI-ID:

- Mock pack present (`docs/modules/<module>/increments/<NNN>/brief.md`): inventory every labeled element **before** opening live (classes E-HEAD, E-THEAD, E-ICON, E-FILE, E-META, E-CTA, E-FOCUS, E-MOTION, E-ALT, E-EXTRA); score each `match | drift | miss | extra | n/a-logic-fr | n/a-data` (n/a-data only after naming the fixture tried). Unscored element → `reject`.
- Measure text with `getComputedStyle` (family/size/weight/transform) — Δsize > 2px or different weight/transform = drift.
- Glyph identity and asset **generation** per mock file (a leftover previous-generation icon, or one SVG reused where crops differ = miss). Full-page mock, not only the fold.
- Live-only headings/blocks = drift. Chrome follows the mock; **logic follows FR** (`n/a-logic-fr` + finding in `verdicts.yaml` + note in `docs/modules/<module>/design.md`).
- Kit match: new controls are `Ui*`, regions map to recipe KIT-IDs (former V-LIVE rows; tokens are already enforced by TOK lint).
- Interaction rows that probes cannot see: open destructive dialogs, submit empty forms (must stay), slider crossfade vs instant swap (t = 0/150/300/450 ms), tooltip vs always-visible caption.
- UX-CR judgment rows on live: UX-CR-01 one primary, -03 same look ≠ same behavior, -04 sibling pattern, -06 CTA slot.

## Admin panel (Filament) addendum

Pick one etalon list. Live: Title Case headers vs siblings, header∥cell first-glyph Δ ≤ 2px, short badges one line, tables not chewed (the `tables` probe + project helper), one font/size per header row (`.cursor/skills/filament-livewire-patterns/SKILL.md` ADM-TYPE / ADM-CMS-LIST: two CMS lists + one sibling on the same verdict).

## Verdict

| Probes | Baseline | Vision | Overall |
| --- | --- | --- | --- |
| any red | — | — | `reject` |
| green | unexplained drift | — | `reject` |
| green | ok | P0 miss/drift or unscored element | `reject` |
| green | ok | ≤3 NB, no P0 | `minor_drift` |
| green | ok | all match | `consistent` |

Template: `docs/templates/module/increments/001/verdicts.yaml`. Never patch Vue to make the verdict green.
