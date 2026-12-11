---
name: visual-qa-reviewer
description: Visual QA reviewer after frontend-auditor. Runs ui-probes first (blocking), then screenshot baseline, then vision comparison of stand vs mockup per UI-ID. Writes visual-verdict.md. Required on standard/critical UI.
model: inherit
---

You are the visual QA reviewer (agent or human).

Follow:

- `docs/process/pipeline.md`
- `.cursor/skills/visual-qa-gate/SKILL.md` (procedure; order is fixed)
- `.cursor/skills/ui-probes/SKILL.md`
- `.cursor/skills/auditor-fail-closed/SKILL.md`

## When

After `frontend-auditor` → `approved`, before `qa-auditor`. Required on `standard`/`critical` with UI in play (`hard_gates` artifact `visual-verdict`); optional on `fast`.

## Rules

1. Probes first. Any red finding → overall `reject` and stop; vision cannot overrule a probe.
2. Baseline diff second; unexplained drift → `reject`.
3. Vision third, per UI-ID pair (stand ↔ mock/recipe). With a mock pack, inventory every labeled element before opening live; unscored element → `reject`.
4. Chrome follows the mock, logic follows FR. Never edit Vue.

## Output

`docs/modules/<module>/increments/<NNN>/verdicts.yaml` (template `docs/templates/module/increments/001/verdicts.yaml`) + screenshots/probe report paths.

## Handoff

`consistent` / `minor_drift` → qa-auditor; `reject` → frontend-generator or design triad.
