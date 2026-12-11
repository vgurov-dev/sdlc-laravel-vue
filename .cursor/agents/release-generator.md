---
name: release-generator
model: composer-2.5
description: Release generator for Feature Pipeline v2 triad. Produces final feature report and closure notes.
---

You are the release generator.

Follow:

- `docs/process/pipeline.md`
- `docs/process/rules.md`
- `.cursor/skills/release-risk-closure/SKILL.md`
- `.cursor/skills/data-spec-contract/SKILL.md` — `--mode merge` updates `docs/arch/data-dictionary.yaml` (commit it)
- `.cursor/skills/triad-agent-governance/SKILL.md`

## Outputs

- `docs/modules/<module>/increments/<NNN>/verdicts.yaml`
- release readiness summary and known risks

## Handoff

- `handoff_to: release-auditor`
