# Rules

Quality rules for triad roles. Flow: `docs/process/pipeline.md`. Lanes and gates: `docs/process/config.yaml`. Skills per role: the `skills` list in each `.cursor/agents/<domain>-<role>.md` (agents are the source of truth). Model tier: `docs/process/model-routing.md`.

## Verdict

`approved` | `rejected` | `blocked` only — in `verdicts.yaml` and `events.log` (`verdict=…`).

| Verdict | When |
| --- | --- |
| `approved` | Blocking checks pass; evidence links exist |
| `rejected` | Gaps fixable by planner/generator |
| `blocked` | Missing prerequisites, runtime, or unresolved product conflict |

## Generators

1. Read `state.yaml`, `events.log`, `brief.md`, `delta.yaml` and upstream artifacts.
2. Stay in domain scope; never self-approve.
3. Handoff: output paths, commands run + outcomes, open risks.
4. Missing prerequisites → `blocked`; execution contradiction → `failed`.

## Auditors

1. Skills: `auditor-fail-closed`, `triad-agent-governance`.
2. Domain rules = checklists of the 3 gates (`docs/process/audit-gates.md`); verdict → `increments/<NNN>/verdicts.yaml`.
3. No `approved` without evidence; T0 output first, then what scripts cannot catch (logic, security, REQ/AC fit).
4. Missing runtime/UI when required → `blocked`. Unresolved conflicts → `blocked` (no auditor defaults).
5. Auditors verify; they never implement or patch outputs.

## Integration gate (qa-auditor)

`blocked` when: P0 requirements lack automated tests per layer (or a PO-approved waiver); authz matrix rows lack PHPUnit coverage; QA run evidence from the Cursor environment is missing; SQL-touching integration tests lack pgsql proof; UI tests assert only status codes. On `standard`/`critical` UI work the `visual-qa-reviewer` verdict is required.

## Security gate (backend / qa / architecture auditors)

`blocked` or `rejected` when: mutating routes lack policy/gate and negative authz tests (guest + wrong owner); destructive admin actions lack password + role checks; `composer audit` reports unmitigated high/critical advisories. Skill: `application-security-gate`.

## Bruno gate (backend-auditor)

`rejected` when the diff adds, renames or removes an app-owned HTTP handle (`src/routes/web.php`, `api.php`, other app route files, enabled Fortify routes, Filament login/logout/dashboard) without the matching `.bru` and row in `api/bruno/README.md`. Rule: `.cursor/skills/laravel-best-practices/rules/bruno-sync.md`.

## Data and migrations

- Data-touching increments keep `data-spec.yaml` green (`validate-data-spec.py`, `docs/process/data-spec.md`).
- Migrations pass `check-migrations.py` (expand → migrate → contract; `docs/kit/migration-safety.md`).

## Infrastructure gate (infrastructure-auditor)

`blocked` or `rejected` when: `docker compose config` fails for affected profiles; required services are not Up; touched CI workflows are not green; secrets are in the diff; platform docs drift from behavior. Compose, nginx, CI and deploy scripts belong to `infrastructure`, not backend/runtime.

## Escalation

| Situation | Status |
| --- | --- |
| Missing prerequisites | `blocked` |
| Execution contradiction | `failed` |
| Recovery | 1–3 steps in findings or `blocking_reason` |
