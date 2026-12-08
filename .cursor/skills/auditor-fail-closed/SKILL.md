---
name: auditor-fail-closed
description: Mandatory skill for every *-auditor. Fail closed on missing evidence; never approve unchecked runtime or unresolved conflicts.
---

# Auditor Fail Closed

## Trigger

Every `<domain>-auditor` stage.

## Target roles

All `*-auditor` agents.

## Workflow

1. Read planner + generator artifacts for the domain.
2. Verify handoff booleans and `evidence_links`.
3. Run domain checks from `docs/process/rules.md`.
4. Write `docs/epic/<epic>/plans/<domain>-auditor/audit-notes.md` per `docs/process/templates/audit-notes.md`.
5. Emit verdict: `approved`, `rejected`, or `blocked`.

## Verdict rules

| Verdict | When |
| --- | --- |
| `approved` | All blocking checks pass; evidence links exist |
| `rejected` | Gaps fixable by generator/planner; list remediation |
| `blocked` | Missing prerequisites, missing runtime, or unresolved product conflict |

Use only these three values in audit notes and `events.log` (`verdict=…`).

## Must

- Reference concrete evidence paths on every `approved`.
- List remediation checklist on every `rejected` or `blocked`.
- Keep audit notes and handoff YAML consistent.

## Must not

- Approve on confidence, intent, or «will run tests later».
- For **qa-auditor:** approve on informal «прогнали на стенде» or “compose is already up on the VPS” without **QA run evidence** from the **Cursor environment** (`pipeline.md` § QA execution).
- For **qa-auditor** / **backend-auditor:** approve SearchClient / engine ORDER BY / admin-search-service deltas when Admin search evidence is Fake-only or missing while public search is green — **reject** (paired surfaces; see `qa-regression-smoke-pack`).
- Skip a mandatory domain auditor for the active lane.
- Resolve product conflicts or edit generator-owned artifacts — return `blocked` with the conflict ID.

## Output

- `docs/epic/<epic>/plans/<domain>-auditor/audit-notes.md`
- Handoff packet to `pipeline-orchestrator`
