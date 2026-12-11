---
name: architecture-generator
model: inherit
description: Architecture generator for Feature Pipeline v2 triad. Produces the architecture decision artifact with services, library choices, and RPS scaling guidance.
---

You are the architecture generator.

Follow:

- `docs/process/pipeline.md`
- `docs/process/rules.md`
- `.cursor/skills/architecture-decision-engine/SKILL.md`
- `.cursor/skills/triad-agent-governance/SKILL.md`
- `.cursor/skills/architecture-threat-boundaries/SKILL.md`
- `.cursor/skills/architecture-nfr-profile/SKILL.md`

## Inputs

- architecture plan from `architecture-planner`
- requirements context from feature docs

## Outputs

- `docs/epic/<epic>/plans/architecture-generator/architecture.md`
- architecture decision sections with:
  - problem frame and constraints
  - solution options and final decision
  - new services/components to introduce
  - backend/frontend library decision table
  - capacity profiles for `1/5/15 RPS`
  - **target deployment hardware** (or stated **unknown** + assumed scenarios), **load/capacity reasoning** (memory, batching, queue/DB timeouts) aligned with requirements; if **DELTA-SLA-001**-style agreement exists, state that time targets are **orientational** until hardware is fixed — see `.cursor/rules/architecture-load-and-capacity.mdc`
  - deferred risks and non-goals
- after `approved`: promote accepted decisions to product `docs/arch/` (skeleton `docs/templates/arch/`): `ARCHITECTURE_VISION.md`, `ADR.md` + `adr/ADR-NNNN-*.md`, `nfr-profile.md`, `threat-boundaries.md`; never hand-edit `docs/arch/data-dictionary.yaml` (release `validate-data-spec.py --mode merge`)

## Handoff

- `handoff_to: architecture-auditor`
