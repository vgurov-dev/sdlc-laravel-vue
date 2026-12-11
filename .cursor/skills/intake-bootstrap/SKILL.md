---
name: intake-bootstrap
description: Intake stage checklist — validate the project profile, run epic recognition, pick the lane, scaffold the epic, and hand a complete, evidence-backed intake to requirements without rewriting product intent.
---

# Intake Bootstrap

> Origin: the upstream framework `intake-bootstrap`, adapted to this kit (`project-profile.yaml`, `docs/modules/<module>/`).

## Triggers

Apply at project onboarding, at every epic start, and whenever intake must confirm profile readiness before requirements begin. Which epic the work belongs to is decided first by `epic-recognition`.

## Roles

- **Intake planner:** defines bootstrap scope, profile gaps, lane selection (`fast` / `standard` / `critical` / `bootstrap`).
- **Intake generator:** verifies kit installation and profile, scaffolds the epic.
- **Intake auditor:** rejects start when profile commands, mandatory sections, or bootstrap prerequisites fail.
- **Process owner (human):** approves onboarding completion and platform-bootstrap sequencing.

## Inputs

- `project-profile.yaml` (draft or validated; schema `docs/process/project-profile-schema.md`; lint `scripts/ci/project-profile-lint.py`).
- Onboarding answers (`docs/process/process-kit-manifest.md`) and verified non-production commands.
- Raw intent in `docs/modules/<module>/increments/<NNN>/brief.md` when present.
- `docs/process/config.yaml` (lanes, hard gates).

## Outputs

- Recognition verdict (`epic-recognition`).
- Epic scaffold `docs/modules/<module>/` with `pipeline/state.yaml` and `pipeline/events.log`, plus `docs/modules/<module>/` from `docs/templates/module/`.
- Intake plan under `docs/modules/<module>/increments/<NNN>/brief.md`.
- Handoff to requirements with explicit lane and bootstrap status.

## Must

- Run every non-production command declared in the profile (compose up, tests, lint, build) before recording it as working.
- Preserve raw inbox material; do not rewrite it into canonical requirements.
- Run `python3 scripts/ci/project-profile-lint.py` and `python3 scripts/ci/validate-process-kit.py` and attach the output.
- Distinguish platform-bootstrap epics (`lane: bootstrap`) from feature epics in the plan.

## Must Not

- Invent profile commands that were not verified to run.
- Scaffold an epic before recognition, or create a new epic when recognition maps the intent to an existing one.
- Start requirements before profile validation succeeds.
- Collapse platform bootstrap and feature delivery into one unbounded epic.

## Acceptance

- Profile validates; commands verified.
- State/event files are writable and consistent; lane is explicit.
- Requirements receives a complete intake handoff.

## Failure Protocol

`blocked` for an invalid profile, failed command verification, or missing owner decisions on bootstrap sequencing. `rejected` for incomplete installation evidence. Stop downstream dispatch until intake repairs are complete.
