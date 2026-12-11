# Rules

Skills and quality rules for triad roles. Process flow: `docs/process/pipeline.md`. Lanes: `docs/process/config.yaml`.

Agent definitions: `.cursor/agents/<domain>-<role>.md` must match this file. Model tier per agent: `docs/process/model-routing.md`.

---

## Verdict (auditors)

`approved` | `rejected` | `blocked` only — in `audit-notes.md` and `events.log` as `verdict=…`.

| Verdict | When |
| --- | --- |
| `approved` | Blocking checks pass; evidence links exist |
| `rejected` | Gaps fixable by generator/planner |
| `blocked` | Missing prerequisites, runtime, or unresolved product conflict |

---

## Global — generators

1. Read `state.yaml`, `events.log`, upstream artifacts.
2. Stay in domain scope.
3. Evidence link per output.
4. Do not self-approve.
5. `blocked` or `failed` on missing prerequisites.

---

## Audit v2 — 3 gates (docflow v2)

New increments: LLM audit runs as **3 gates** (Spec → Code → Acceptance), Release is deterministic
(`validate-verdicts.py --release-ready`). Gate input = `git diff` + T0 script output, never prose dumps.
Verdict → `increments/<NNN>/verdicts.yaml` (`validate-verdicts.py`). Domain auditor rules below = gate checklists.
Details: `docs/process/audit-gates.md`, `docs/process/model-routing.yaml` (`gates`, `lanes`).

## Global — auditors

1. Skill: `auditor-fail-closed`.
2. Output: `docs/epic/<epic>/plans/<domain>-auditor/audit-notes.md` per `docs/process/templates/audit-notes.md`.
3. No `approved` without evidence.
4. Missing runtime/UI when required → `blocked`.
5. Unresolved conflicts → `blocked` (no auditor defaults).
6. Orchestrator waits for `approved` before next domain.

---

## Grandfather — UI compiler (`artifact_gates.effective_at`)

Recipe rows (UI-ID, stress matrix), per-row kit checklist, ui-probes (UIP-*), `visual-verdict.md` and acceptance artifacts apply to **new** `design-auditor` / `frontend-auditor` / `qa-auditor` / `visual-qa-reviewer` / `acceptance-auditor` runs whose `events.log` `stage_done` (or notes `checked_at`) is **on or after `artifact_gates.effective_at`**.

- Historical `approved` notes stay valid. Do not reopen them to `rejected` for collapsed `V-01…V-10` or a missing recipe/verdict file.
- Open UI epics: backfill canonical `plans/design-generator/screen-recipe.md` **or** record `events.log` `artifact_gate_waived | screen-recipe | reason=…` (same for `visual-verdict`) before the next post-date auditor run.
- CI (`validate-pipeline-auditors.py`) enforces `hard_gates` `artifact:` entries using the same `artifact_gates.effective_at`. Epics whose trigger auditor timestamp is before that instant are skipped.
- **UX-H + UX-CR-01…06** (`.cursor/skills/ux-heuristic-audit/SKILL.md`): same date for **new** `design-auditor` UI runs — missing tables, collapsed pass, any applicable `0`, or sum below 70% → `rejected` / visual `reject`. Historical `approved` notes **without** these tables stay valid. **Not** a `hard_gates` artifact (test rollout; no CI body scan).

Canonical recipe path: `docs/epic/<epic>/plans/design-generator/screen-recipe.md` (the former `frontend-designer-coder` draft path is retired).

---

## Role separation

| Role | Does | Does not |
| --- | --- | --- |
| Generator | Implements; records checks | Final sign-off |
| Auditor | Verifies; verdict | Implement or patch outputs |

---

## Skills — generators

All: `triad-agent-governance`.

| Role | Additional |
| --- | --- |
| `intake-generator` | `epic-recognition`, `intake-bootstrap` |
| `requirements-generator` | `requirements-architecture-management`, `requirements-discovery-pack` |
| `architecture-generator` | `architecture-decision-engine`, `architecture-threat-boundaries`, `architecture-nfr-profile` |
| `design-generator` | `design-spec`, `design-audit` (self-check), `ux-heuristic-audit` (self-score on recipe; not a verdict); figma branch uses same role (no separate figma-designer); figma branch also `figma-kit-map.md` |
| `contracts-generator` | `contracts-quality-gate`, `data-spec-contract` (writes `traceability/data-spec.yaml`) |
| `infrastructure-generator` | `infrastructure-compose-delivery`, `ci-workflow-delivery`, `docker-compose-runtime-preflight`, `application-security-gate`, `vps-ci-cd-delivery` when remote, `vps-deploy-integration-gate` after deploy, `observability-platform-gate` when Loki/Grafana scope, `git-branch-handoff-preflight`, `platform-security-baseline` |
| `backend-generator` | `laravel-best-practices`, `laravel-backend-delivery`, `backend-db-safety-gate`, `application-security-gate`, `implementation-contract-safety`, `change-integration` |
| `frontend-generator` | `vue-frontend-delivery`, `design-spec` (consume recipe, render `data-ui`), `ui-probes` (static lint + live probes before handoff), `ui-states`, `vue-inertia-contract-safety`, `vue-component-architecture`, `tailwindcss-development`, `vue-performance-and-reactivity`, `vue-a11y-patterns`, `frontend-docker-integration-gate`, `vue-testing-and-smoke-gate`, `docker-compose-runtime-preflight`, `git-branch-handoff-preflight`, `implementation-contract-safety`, `change-integration` |
| `qa-generator` | `qa-executor-phpunit`, `qa-contract-verification`, `qa-integration-testing-laravel`, `application-security-gate`; when `lane: bootstrap` → `qa-bootstrap-gate` instead of phpunit/testing-workflow |
| `runtime-generator` | `runtime-evidence-pack`, `backend-db-safety-gate` if DB impact |
| `acceptance-generator` | `acceptance-verification` (evidence per checklist row; never edits code) |
| `release-generator` | `release-risk-closure` |

Planners: `planner-scope-guardrails` + domain skills where listed above for same domain.

Explicit planner additions:

| Role | Additional (beyond generator parity where noted) |
| --- | --- |
| `design-planner` | `design-spec` (incl. stress-state matrix), `design-audit` (self-check), `ux-heuristic-audit` (optional self-check) |
| `frontend-planner` | `vue-frontend-delivery`, `design-spec`, `vue-inertia-contract-safety`, `ui-states` (§ UX states = probe input), `vue-component-architecture` |
| `acceptance-planner` | `acceptance-verification` (runs early: right after `requirements-auditor` approved) |
| `contracts-planner` | `contracts-quality-gate` |
| `backend-planner`, `frontend-planner` (contract surfaces) | `implementation-contract-safety` (identify contract surfaces and compatibility obligations; `change-integration` is generator/auditor only) |
| `backend-planner` | `laravel-backend-delivery`, `laravel-best-practices` (`rules/bruno-sync.md`) — every plan includes a Bruno section |

---

## Skills — auditors

All: `auditor-fail-closed`, `triad-agent-governance`.

| Role | Additional |
| --- | --- |
| `intake-auditor` | `epic-recognition`, `intake-bootstrap` |
| `requirements-auditor` | `requirements-architecture-management`, `requirements-discovery-pack`; blind second extraction of requirements from the source + `validate-requirements-coverage.py --stage requirements` green |
| `architecture-auditor` | `architecture-decision-engine`; `application-security-gate` when the wave mutates auth, Filament login/path, destructive actions, uploads, or policies (SEC-* and FIL-01…FIL-06 in audit-notes), `architecture-threat-boundaries`, `architecture-nfr-profile` |
| `design-auditor` | `design-audit` (DC-AUD + kit checklist), `design-spec`, `ux-heuristic-audit` (UX-H + UX-CR-01…06) |
| `contracts-auditor` | `contracts-quality-gate`, `data-spec-contract` (`validate-data-spec --mode=plan` green, else no `approved`) |
| `infrastructure-auditor` | `infrastructure-compose-delivery`, `ci-workflow-delivery`, `docker-compose-runtime-preflight`, `application-security-gate`, `vps-deploy-integration-gate` when remote, `observability-platform-gate` when observability scope, `git-branch-handoff-preflight`, `platform-security-baseline` |
| `backend-auditor` | `laravel-best-practices`, `qa-contract-verification`, `backend-db-safety-gate`, rule `design-concept-compliance.mdc` (Filament UI scope), `application-security-gate`, `docker-compose-runtime-preflight`, `git-branch-handoff-preflight`, `implementation-contract-safety`, `change-integration`, `data-spec-contract` (`validate-data-spec --mode=impl`) |
| `frontend-auditor` | `vue-frontend-delivery`, `ui-probes` (UIP-01…04, blocking), `ui-states`, `vue-inertia-contract-safety`, `vue-component-architecture`, `vue-a11y-patterns`, `vue-testing-and-smoke-gate`, `frontend-docker-integration-gate`, `qa-contract-verification`, `docker-compose-runtime-preflight`, `git-branch-handoff-preflight`, `implementation-contract-safety`, `change-integration` |
| `qa-auditor` | `qa-testing-workflow`, `qa-e2e-browser-tests`, `visual-qa-gate` (required on `standard`/`critical` UI; `fast` = screenshot evidence OK), `qa-contract-verification`, `qa-regression-smoke-pack`, `qa-nfr-checks`, `qa-integration-testing-laravel`, `application-security-gate`, `docker-compose-runtime-preflight`; read `docs/testops/PLAYWRIGHT_MCP.md` for MCP self-check (exploratory only); when `lane: bootstrap` → `qa-bootstrap-gate` (BQA-*) instead of full QA stack; **`validate-traceability.py`** + **`validate-requirements-coverage.py`** on impl PRs (`traceability.md`) |
| `runtime-auditor` | `runtime-evidence-pack`, `backend-db-safety-gate`, `docker-compose-runtime-preflight` |
| `acceptance-auditor` | `acceptance-verification` (ACA-01…05; approves only with zero P0 rows `not_verified` / `not_implemented`; `validate-acceptance.py` + `validate-requirements-coverage.py` green) |
| `release-auditor` | `release-risk-closure` |

Orchestrator: `pipeline-architecture-governance`, `triad-agent-governance`.

Optional (not domains): `skill-factory` (`skill-factory` — do not treat as triad); `visual-qa-reviewer` (`visual-qa-gate`: probes → baseline → vision; ADM-TYPE fonts in `admin-panel-screens.md`); on-demand Cursor `security-review` (PO ask — pairs with architecture-auditor SEC-*).

---

## Skill map (cross-reference)

| Skill | Roles |
| --- | --- |
| `auditor-fail-closed` | all `*-auditor` |
| `planner-scope-guardrails` | all `*-planner` |
| `architecture-decision-engine` | architecture planner/generator/auditor |
| `architecture-threat-boundaries`, `architecture-nfr-profile` | architecture planner/generator/auditor (before options are selected; NFR targets feed `qa-nfr-checks`) |
| `epic-recognition`, `intake-bootstrap` | intake planner/generator/auditor |
| `requirements-discovery-pack` | requirements planner/generator/auditor (`CONTEXT.md` before architecture) |
| `platform-security-baseline` | infrastructure planner/generator/auditor |
| `implementation-contract-safety`, `change-integration` | backend/frontend planner (contract safety) and generator/auditor (both) |
| `contracts-quality-gate` | contracts planner/generator/auditor |
| `backend-db-safety-gate` | backend generator/auditor, runtime generator/auditor |
| `application-security-gate` | backend generator/auditor, qa generator/auditor, infrastructure generator/auditor, architecture-auditor (auth/admin mutations), on-demand security-review |
| `infrastructure-compose-delivery` | infrastructure generator/auditor |
| `ci-workflow-delivery` | infrastructure generator/auditor |
| `observability-platform-gate` | infrastructure generator/auditor (when scope) |
| `qa-integration-testing-laravel` | qa generator/auditor (not bootstrap lane) |
| `qa-bootstrap-gate` | qa planner/generator/auditor when `lane: bootstrap` |
| `ui-states` | frontend planner/generator/auditor, qa-generator (state matrix + contract regression) |
| `design-spec` | design planner/generator (writes), design-auditor, frontend planner/generator, visual-qa-reviewer (read); SSOT `docs/platform/design-system/` |
| `design-audit` | design-auditor (verdict), design planner/generator (self-check) |
| `ui-probes` | frontend generator (run), frontend-auditor (UIP-01…04), visual-qa-reviewer (step 1), CI (`ui-static-lint.py`) |
| `skill-factory` | skill-factory on-demand agent (**not** a triad domain) |
| `ux-heuristic-audit` | design planner/generator (self-score), design-auditor (verdict). UX-H + UX-CR-01…06 on paper; live chrome → `ui-probes`. **Not** CI. |
| `vue-frontend-delivery` | frontend planner/generator/auditor |
| `acceptance-verification` | acceptance planner/generator/auditor |
| `data-spec-contract` | contracts planner/generator/auditor (`--mode=plan`), backend generator/auditor + qa (`--mode=impl`), release (`--mode=merge`) |
| `vue-a11y-patterns` | frontend generator/auditor |
| `visual-qa-gate` | visual-qa-reviewer after frontend-auditor (**required** `standard`/`critical` UI); qa-auditor reads the verdict |
| `vue-component-architecture` | frontend generator/auditor |
| `vue-testing-and-smoke-gate` | frontend generator/auditor |
| `frontend-docker-integration-gate` | frontend generator/auditor |
| `tailwindcss-development` | frontend generator |
| rule `design-concept-compliance.mdc` | glob on `src/resources/**`, `app/Filament/**` — loaded automatically for any UI edit |
| `qa-e2e-browser-tests` | qa-planner, qa-generator, qa-auditor (browser/smoke scope) |
| `docs/testops/PLAYWRIGHT_MCP.md` | qa-planner, qa-generator, qa-auditor — mandatory MCP self-check before browser/TestOps sign-off |
| `runtime-evidence-pack` | runtime planner/generator/auditor |
| `release-risk-closure` | release planner/generator/auditor |

---

## Integration gate

`qa-auditor` → `blocked` if P0 matrix rows lack automated tests (per layer) or waiver, or if authz matrix rows lack PHPUnit coverage, **or** if the **Cursor-environment primary run** is missing **QA run evidence** (environment name, git SHA, commands, pass/fail counts or log excerpt in the epic QA report **and** a PR comment or PR body section). Informal «прогнали на стенде» / “compose is already up on the stand” is **not** evidence. Shared VPS / staging compose does not substitute. Do **not** require Playwright E2E in GitHub Actions. **That CI rule does not skip Playwright from increment DoD** once `qa_plan` includes `SM-*` rows (including Filament admin). GAP-UI screenshots do not replace that Playwright. **Exception:** lane `bootstrap` — apply `qa-bootstrap-gate` (BQA-* in the Cursor environment) instead; PHPUnit/TestOps/MCP not required until application exists.

The QA triad **reports to the orchestrator**. Frontend skip / Filament skip / historical «SM not blocking» waivers are **not** a DoD off-ramp without **explicit PO ok**. PO-found defects → QA triad first, then Dev; they are **bugs**, not waivers.

**SQL / UI integration tests:** tests under `src/tests/Feature/` (process layer **`integration`**; `feature` is a deprecated alias) that hit SQL must run (or be proven equivalent) on **pgsql** matching production — sqlite PHPUnit green is not production-DB proof. Livewire/UI tests in that layer must `assertDontSee` catch-all error copy, not only HTTP 200 / `assertSuccessful`. Missing pgsql proof or status-only UI asserts → `qa-auditor` `blocked` / `rejected`. See `pipeline.md` § SQL Feature tests.

**Visual verdict:** on lanes `standard`/`critical` when frontend is in play, `plans/qa-planner/visual-verdict.md` is required for `qa-auditor` runs on or after `artifact_gates.effective_at` (`hard_gates` artifact `visual-verdict` + CI). Evidence is Playwright **or** HTTP screenshots. Lane `fast`: GAP-UI screenshots suffice **for visual-verdict**. They still do **not** replace approved Playwright SM for admin-panel P0 once those rows are in `qa_plan`. Grandfather / waiver: see **Grandfather — UI compiler** above. On **new** visual-qa runs, the same file must include UX-H + UX-CR tables (prompt fail-closed, not CI).

## Security gate

`backend-auditor` / `qa-auditor` → `blocked` or `rejected` when:

- Mutating routes lack policy/gate and negative authz tests (guest + wrong owner).
- Authz matrix in QA plan has uncovered POST/PUT/PATCH/DELETE rows.
- `composer audit` reports unmitigated high/critical advisories for changed dependencies.

Skill: `application-security-gate`. CI enforces `composer audit` and PHPStan L5 on `app/`.

## Bruno gate

`backend-auditor` → `rejected` when the backend diff adds, renames, or removes an **app-owned HTTP handle** and `api/bruno/` is missing the matching `.bru` **or** the matching row in `api/bruno/README.md`. Unchecked coverage → `blocked`.

Match: named handle → `docs.route` + README Route = Laravel name, plus method + path. Unnamed handle (`GET /up`) → token `none`, plus method + path.

| Include | Exclude |
| --- | --- |
| Routes in `src/routes/web.php`, `src/routes/api.php` and any other app-owned route files (e.g. a dedicated feeds file) | `src/routes/console.php` |
| Laravel health `GET /up` (unnamed; Route token `none`) | Framework internals |
| Fortify routes for **enabled** features (`config/fortify.php`); names = registered Laravel names | Disabled Fortify features |
| Admin panel (Filament) **GET login / POST logout / GET dashboard** only | Admin-panel Livewire internals (`/admin/*/...`), including login **submit** (not `POST /admin/login`) |

Canonical path: **`api/bruno/`** (repo root). Rule: `.cursor/skills/laravel-best-practices/rules/bruno-sync.md`.

- `backend-planner` **always** writes a Bruno section in the plan (handle table or explicit `n/a`). Template: `docs/templates/backend-planner/backend-plan.md`.
- `backend-generator` syncs `.bru` + README in the same change (`laravel-backend-delivery`).

## Infrastructure gate

`infrastructure-auditor` → `blocked` or `rejected` when:

- `docker compose config` fails for affected profiles (INF-01).
- Required services not Up for declared profile (INF-02).
- Touched CI workflows not green on PR (INF-03).
- Secrets committed in diff (INF-04).
- Platform spec drift when behavior changed (INF-05).

**Ownership:** compose, nginx, CI workflows, deploy scripts — `infrastructure` domain, not `backend`/`runtime` generators.

Orchestrator: do not open `contracts-generator` or `frontend-generator` without `design-auditor` → `approved` when design is in epic scope (`lanes.*.design` ≠ `skipped` and `scope_overrides.design` ≠ `skipped`). Lane `bootstrap`: design never dispatched. Lane `fast`: if epic touches `src/resources/js/**` or UI FR rows, set `scope_overrides.design: required` (do not skip design).

Orchestrator: do not open `runtime-generator` without `infrastructure-auditor` → `approved` when infrastructure was in epic scope. Lane `bootstrap`: also `config.yaml` `hard_gate` (`before: runtime` requires `infrastructure-auditor`).

---

## Evidence — generator handoff

- Output paths
- Commands run + outcomes
- Unresolved risks listed

## Evidence — auditor handoff

- `audit-notes.md` with verdict table
- For **qa-auditor:** **QA run evidence** (Cursor environment name, git SHA, commands, pass/fail) — see `pipeline.md` § QA execution. Also: pgsql proof for SQL-touching **integration** tests (`src/tests/Feature/`); Livewire/UI `assertDontSee` catch-all error copy; Playwright SM evidence when those rows are in `qa_plan`.
- Handoff YAML matching `verdict` and `evidence_links`
- `events.log`: `stage_done | <domain>-auditor | verdict=…`

---

## Escalation

| Situation | Status |
| --- | --- |
| Missing prerequisites | `blocked` |
| Execution contradiction | `failed` |
| Recovery | 1–3 steps in audit notes or `blocking_reason` |
