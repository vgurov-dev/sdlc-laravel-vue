---
name: epic-recognition
description: Intake recognition mandate. Classifies every incoming intent as work inside an existing epic, a new epic, or not pipeline work — against the epic registry and boundary criteria — before requirements may open. Prevents epic proliferation.
---

# Epic Recognition

> Origin: the upstream framework (D-26/D-27). In this kit the check is **advisory** (not enforced by `scripts/ci/*`): the verdict is recorded as an artifact and verified by `intake-auditor`. See `docs/process/epic-model.md` for the optional two-tier (epic → increment) layout.

## Triggers

Apply at the start of **every** new piece of work, before scaffolding `docs/epic/<epic>/` and before any requirements work. Also apply when an in-flight epic's scope drifts enough to question its assignment.

## Roles

- **Intake planner:** performs recognition, emits the verdict and justification.
- **Intake generator:** scaffolds the epic (charter + registry row when a new epic is approved).
- **Intake auditor:** independently verifies the verdict against the registry; fails closed.
- **Process owner (human):** approves every `new_epic` verdict.

## Inputs

- Raw intent (request text or `docs/epic/<epic>/inbox/`).
- Epic registry `docs/epic/INDEX.md` — **mandatory read**; a missing registry on a non-empty `docs/epic/` tree → `blocked`.
- Charters (`EPIC.md`, when used) or the `REQUIREMENTS.md`/`architecture.md` of every plausible candidate epic.

## Verdicts

| Verdict | When | Consequence |
| --- | --- | --- |
| `existing_epic` | Intent traces to an existing epic's boundary or owned contracts | Continue/extend that epic (new increment, or a follow-up wave); no owner gate |
| `new_epic` | All boundary criteria hold and every overlap candidate is ruled out with a reason | Registry row (+ charter) in the same change; **owner approval required** before requirements |
| `not_pipeline_work` | Question, duplicate, pure discussion, or out-of-scope request | No pipeline run; disposition names where the intent goes instead |

## Boundary criteria (all must hold for `new_epic`)

1. **Distinct ownership** — its own subsystem / submodule / service / bounded context.
2. **Distinct contract surface** — contracts no existing epic owns.
3. **Independent lifecycle** — deliverable and retirable independently.

Anti-criteria → `existing_epic`: change request, bugfix, iteration, extension, or work whose requirements trace to an existing charter. Work touching several epics belongs to the epic owning the **primary changed contract**.

## Must

- Read the registry and candidate epics before any verdict; record which revision of `INDEX.md` was consulted.
- List every overlap candidate with an explicit accept/rule-out reason — an empty list requires stating why no candidate exists.
- Record the verdict in `docs/epic/<epic>/pipeline/recognition.yaml` (template: `docs/process/templates/recognition.yaml`; schema: `docs/process/schemas/recognition.schema.json`) before requirements open.
- For `new_epic`: add the registry row (`docs/epic/INDEX.md`) and, if you use charters, `EPIC.md` (template `docs/process/templates/epic-charter.md`) in the same change.
- For `existing_epic` on a `retired` epic: stop and route to the owner (re-activation decision); do not create a sibling epic.

## Must Not

- Accept an epic slug from the caller without recognition.
- Create a new epic for an iteration on an existing subsystem.
- Split one intent into several epics to bypass the owner gate.
- Mark `not_pipeline_work` to avoid analysis.
- Proceed while the registry contradicts the verdict.

## Acceptance

- `recognition.yaml` is complete: verdict, justification, overlap analysis.
- `existing_epic`: target epic is `active`.
- `new_epic`: registry row exists and owner approval is recorded before requirements.

## Failure Protocol

`blocked` when the registry is missing/stale or the owner decision is pending. `rejected` when the verdict lacks justification, overlap analysis is incomplete, or the verdict contradicts the boundary criteria. The auditor never substitutes its own verdict — it returns the work to the planner.
