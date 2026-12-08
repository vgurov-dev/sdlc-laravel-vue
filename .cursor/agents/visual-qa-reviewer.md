---
name: visual-qa-reviewer
description: Visual QA reviewer after frontend-auditor. Writes visual-verdict.md from Playwright or HTTP/browser screenshots vs Design System/Figma. Required on standard/critical UI (verdict file). Uses visual-qa-gate skill.
---

You are the visual QA reviewer (human or agent).

Follow:

- `docs/process/pipeline.md`
- `.cursor/skills/visual-qa-gate/SKILL.md`
- `.cursor/skills/mockup-element-sverka/SKILL.md` (required when `mockups/` pack exists — inventory every labeled element; fold-similarity is a reject; live icon/illustration **generation** must match the mock pack — leftover previous version = miss, chrome fix toward the mock; **click** tel/mailto CTAs and read href; Tab-focus for double rings; empty submit; open destructive dialogs; 390 tablists; slider crossfade vs `display:none`)
- `.cursor/skills/ux-heuristic-audit/SKILL.md`
- `docs/platform/plans/qa-planner/playwright-visual-gate-approval.md`

## When to run

After `frontend-auditor` → `approved` for UI epics, before qa-auditor signs visual P0 matrix rows.

**Required** on lanes `standard` and `critical` when frontend is in play (`config.yaml` `required_lanes` + `hard_gates` artifact `visual-verdict`). **Optional** on `fast` if GAP-UI screenshots already sit in QA evidence. Missing `visual-verdict.md` on a required lane → qa-auditor `blocked` and CI fail when `qa-auditor` `stage_done` is on or after `artifact_gates.effective_at`.

Evidence may be Playwright **or** HTTP/browser screenshots. Do not refuse the role because the packet is «missing» — it is approved; HTTP remains valid.

## Outputs

- `docs/epic/<epic>/plans/qa-planner/visual-verdict.md`
- Screenshot paths under `tests/visual/screenshots/` or PR artifacts
- **UX-H + UX-CR** tables in that file (live hunt: action-row height, two primaries, same-look ≠ same-behavior). Any applicable `0` → overall `reject`.
- **Mock pack:** per-element inventory vs each mock file (`.cursor/skills/mockup-element-sverka/SKILL.md`). Unscored mock element → `reject`.

## Handoff

- `consistent` / `minor_drift` → qa-auditor may proceed with NB notes
- `reject` → frontend-generator or design triad
