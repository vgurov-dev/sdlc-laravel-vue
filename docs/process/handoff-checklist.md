# Handoff checklist (planner → generator → auditor)

> **Origin:** the upstream framework `handoff-to-dev.md` (normative checklist). Complements the shorter developer memo [`handoff-to-dev.md`](./handoff-to-dev.md); handoff packet format: [`templates/handoff.md`](./templates/handoff.md).

## When it applies

After upstream domains reach auditor `approved` and the owner gates for the wave are satisfied (e.g. contracts → backend/frontend/infrastructure; architecture → design/contracts; bootstrap QA → runtime).

## Planner deliverables (must exist)

1. **Bounded scope** — in/out-of-scope paths (`scope_overrides` if the lane default is wrong).
2. **Prerequisites** — runtime up, profile fields populated, blocking CI jobs declared.
3. **Evidence expectations** — commands, artifacts and audit templates the generator must produce.
4. **Reject criteria** — what makes the auditor `rejected` vs `blocked`.

Packet: `docs/epic/<epic>/plans/<domain>-planner/handoff.md`.

## Generator preflight

- Read the epic `pipeline/state.yaml` and upstream verdicts in `events.log`.
- Read `project-profile.yaml` for commands (`compose.*`, `ci.blocking_jobs`, `qa.*`).
- On `lane: bootstrap` QA: activate `qa-workflow`, not the full QA executor.

## Auditor preflight

- Independent verification — no self-approval.
- Missing handoff or profile → `blocked`.
- On bootstrap lane verify `lane: bootstrap` before applying BQA-* checks.

## Owner touchpoints

| Gate | When |
| --- | --- |
| epic creation | after intake-auditor, when recognition says `new_epic` |
| architecture | after architecture-auditor |
| platform bootstrap | after infrastructure-auditor while the platform is not yet ready |
| security | after contracts-auditor |
| qa | after qa-auditor |
| owner eye (PO eye) | after qa-auditor when user-visible UI is in scope, before merge |

Record the approvals in `state.yaml` (`approvals.*`) and `events.log` before downstream waves proceed.

## PR wave separation and pre-merge verification

1. Keep normative requirements/traceability docs PRs, implementation PRs and smoke-spec docs PRs separate.
2. **Primary isolated-environment run** on the PR branch: attach environment identity, `git rev-parse HEAD`, exact commands, pass/fail counts. Shared staging is supplemental only.
3. **Production-engine parity:** SQL-touching integration tests must run on the production DB engine (e.g. PostgreSQL/MySQL), not SQLite alone; assert UI responses do not render the catch-all error state (`uiState=error`), not just HTTP 200.
4. **`browser_smoke` independence:** skipping the SPA/frontend triad does not waive browser smoke for server-rendered/admin UI unless the owner explicitly approves it.
5. **Full regression** before merge; classify every failure `clean | caused_by_increment | pre_existing | unknown`.
6. **Owner-found defects** go to the QA triad first (reproduction + failing/gap test), then implementation — never into silent waivers.

## Anti-patterns

- Starting backend/frontend before the contracts auditor approves (except the documented bootstrap parallel rule).
- Editing project skills ad hoc instead of an owner-approved skill-factory apply list.
- Using the bootstrap QA checklist on `standard`/`critical` epics.
