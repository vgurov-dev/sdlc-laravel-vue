---
name: gate-fail-closed
description: Mandatory skill for every gate (spec-gate, code-gate, acceptance-gate). Fail closed on missing evidence; never approve unchecked runtime or unresolved conflicts.
---

# Gate Fail Closed

## Trigger

Every gate run (`spec-gate`, `code-gate`, `acceptance-gate`).

## Target roles

`spec-gate`, `code-gate`, `acceptance-gate`, `visual-qa-reviewer`.

## Workflow

1. Read author + author artifacts for the domain.
2. Verify handoff booleans and `evidence_links`.
3. Run domain checks from `docs/process/rules.md`.
4. Write `docs/modules/<module>/increments/<NNN>/verdicts.yaml` per `docs/process/audit-gates.md`.
5. Emit verdict: `approved`, `rejected`, or `blocked`.

## Verdict rules

| Verdict | When |
| --- | --- |
| `approved` | All blocking checks pass; evidence links exist |
| `rejected` | Gaps fixable by author/author; list remediation |
| `blocked` | Missing prerequisites, missing runtime, or unresolved product conflict |

Use only these three values in verdicts.yaml findings and `events.log` (`verdict=…`).

## Must

- Before the verdict run `python3 scripts/ci/validate-verdicts.py --file docs/modules/<module>/increments/<NNN>/verdicts.yaml`; CI and the `subagentStop` hook reject hollow approvals (no evidence rows, unscored checklist/ID rows, no commands run, unchecked required items).
- Reference concrete evidence paths on every `approved`.
- List remediation checklist on every `rejected` or `blocked`.
- Keep verdicts.yaml findings and handoff YAML consistent.
- Reperform or independently inspect the highest-risk checks (do not only read the author's report).
- Distinguish absence of evidence from evidence of absence.

## Must not

- Approve on confidence, intent, or «will run tests later».
- For **code-gate:** approve on informal «прогнали на стенде» or “compose is already up on the VPS” without **QA run evidence** from the **Cursor environment** (`pipeline.md` § QA execution).
- For **code-gate** / **code-gate:** approve SearchClient / engine ORDER BY / admin-search-service deltas when Admin search evidence is Fake-only or missing while public search is green — **reject** (paired surfaces; see `qa-e2e-smoke`).
- Skip a mandatory domain gate for the active lane.
- Resolve product conflicts or edit author-owned artifacts — return `blocked` with the conflict ID.
- Skip a mandatory check because another check passed.
- Convert an unavailable environment into an approval.
- Edit the audited output to make it pass.

## Output

- `docs/modules/<module>/increments/<NNN>/verdicts.yaml`
- Handoff packet to `pipeline-orchestrator`

## Acceptance (from the upstream framework core policy)

- All blocking criteria were evaluated.
- Evidence is current, attributable, and sufficient to reproduce the verdict.
- Conflicts and residual risks are explicit.
- `approved` has no unresolved blocking finding.
- `rejected` and `blocked` identify an owner and next action.

## Failure protocol

`rejected` = evaluated defects remediable by author or author. `blocked` = missing prerequisites, unavailable required evidence, or an unresolved authority conflict. Record the exact missing element, its owner and the recovery action; append the verdict event and return control to the orchestrator.
