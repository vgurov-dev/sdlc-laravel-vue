---
name: release-risk-closure
description: Release triad skill enforcing explicit residual-risk closure and fail-closed release decisions before pipeline completion.
---

# Release Risk Closure

## Trigger

Activate when release domain starts and before any final `done` pipeline closure.

## Target roles

- `release-planner`
- `release-generator`
- `release-auditor`

## Workflow

1. Collect unresolved risks from all previous domains.
2. Classify each risk: `accepted`, `mitigated`, or `blocked`.
3. Build release checklist with mandatory closure gates.
4. Generate final report with explicit risk disposition.
5. Auditor validates closure integrity and release decision.

## Output contract

- `docs/epic/<epic>/plans/release-*/...`
- `docs/epic/<epic>/REPORT.md`
- final handoff to `pipeline-orchestrator`.

## Must

- Maintain explicit unresolved risk register.
- Record approval source for accepted critical risks.
- Fail closed when critical risk lacks disposition.

## Must Not

- Close pipeline with hidden critical blockers.
- Mark risk mitigated without evidence.
- Conflate business acceptance with technical mitigation.

## Acceptance Checks

- REPORT includes unresolved risk section and disposition.
- Critical risks have explicit owner and decision trail.
- Auditor verdict is explicit `approved` / `rejected` / `blocked`.

## Borderline Cases

- Timeboxed mitigation may pass only with accepted residual risk and follow-up date.
- Low-risk deferred items can be accepted if non-goals are explicit.

## Failure / Blocked Response

- Missing risk disposition -> `blocked`.
- Contradictory closure evidence -> `failed` with escalation path.

## Immutable risks and separate dispositions (from the upstream framework D-21/D-22)

- The auditor-authored risk record is never rewritten. Acceptance / rejection / deferral by an authorized owner is a **separate append-only record** (`docs/process/templates/risk-disposition.yaml`) referencing the risk id; the risk itself follows `docs/process/templates/risk.yaml`.
- "Mitigated" needs verified evidence — a future action is not a mitigation; business acceptance is not technical mitigation; never accept risk on behalf of an unauthorized party.
- Generated/execution evidence never becomes the release decision itself. Never default to release.
- For `critical` epics consider the optional frozen-candidate / final-audit flow: `docs/process/final-audit-and-process-feedback.md`.

## References

- https://sre.google/sre-book/launch-checklist/
- https://sre.google/sre-book/release-engineering/
