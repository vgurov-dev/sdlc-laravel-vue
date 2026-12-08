---
name: qa-testing-workflow
description: >-
  Follow the QA workflow for this project: add tester questions to REQUIREMENTS.md, create or update the test plan
  under docs/epic/<epic>/plans/qa-planner/ (never docs/feature/<name>/), and only after user approval proceed to Laravel tests. Testers must actively hunt bugs
  (adversarial, negative paths, UI/API drift) per § Bug-hunting mandate. Primary test run is the Cursor environment on the PR branch with QA run evidence. Use for QA planning, tester questions, or test-case preparation.
---

# QA Testing Workflow

## When to use this skill

Use this skill when the user asks to:
- act as a tester/QA for the project
- define or refine testing process/rules
- create testing plans or test cases from `docs/epic/<epic>/plans/contracts-generator/**`
- prepare feature-level test documentation in `docs/epic/<epic>/plans/qa-planner/**` (**never** `docs/feature/<name>/plans/qa-planner/`)

## Core constraints

- Do not change application code in `src/**` unless the user explicitly allows it.
- Focus on testing documentation and test design only.
- Use requirements/spec documentation as the source of truth — **`docs/epic/<epic>/traceability/`** (`docs/process/traceability.md`).
- **Docs-first:** no impl PR until epic traceability docs merged to `dev`; developers: `docs/process/handoff-to-dev.md`.
- **Primary execution:** **Cursor environment** (Cloud Agents / Cursor env for this repo) on the **PR branch**. Run PHPUnit (`src/tests`) and approved Playwright smoke as specified by the epic QA plan. Bring Compose up in that environment. **Forbidden:** skip because compose is already up on a shared stand/VPS.
- **Search-engine evidence (when the project has one):** if the plan touches search, index query grammar, or index schema — run `<ensure-search-script>` **before** collecting pass/fail evidence. A plain reindex does not wipe a stale index volume. Rule: `.cursor/rules/search-index-full-rebuild.mdc`. Owner for this gate in Cursor = **QA/testing** (runtime preflight shares when search is in scope; deploy owns the canonical wipe on the remote stand).
- **QA run evidence (mandatory):** epic QA report **and** a PR comment or PR body section must include environment name, git SHA, commands run, pass/fail counts or log excerpt. Informal «прогнали на стенде» is **not** evidence. Without the pack, `qa-auditor` → `blocked` / `rejected`.
- **Pre-merge full regression (mandatory for impl PRs with `src/**`):** before merge / at `ready_po_eye`, orchestrator or QA runs **full** `docker compose exec app php artisan test --compact`. On any failure: **signal** failing test names + log path + classification (this-PR vs pre-existing). Do not call the PR «tests green» if the suite is red. Focused ACC/KEEP packs alone are insufficient. See `docs/process/pipeline.md` § Pre-merge full regression.
- **Shared VPS / staging compose:** optional extra, never a substitute.
- **CI:** GitHub Actions does **not** require Playwright E2E (PHPUnit `unit`/`integration` only — `src/tests/Unit/` + `src/tests/Feature/`). **CI-optional ≠ DoD-optional.**
- **`browser_smoke` fail-closed:** Playwright `SM-*` / `tests/smoke/<epic>/` is governed by `scope_overrides.browser_smoke` (default **required** on `standard`/`critical` when any user-visible UI — Filament **or** Vue — is in the wave). **`frontend: skipped` means Vue triad N/A only — never treat it as an SM off-ramp.** Filament admin UI is backend-delivered and still needs browser smoke. Skip SM only with `browser_smoke: skipped` + explicit PO ok + matrix waiver.
- **Profile:** read `project-profile.yaml` — if `qa.testops: none`, skip TestOps/MCP/ReportPortal requirements (use `qa-bootstrap-gate` when `lane: bootstrap`). If `reportportal`, follow TestOps docs below.
- **TestOps (when `qa.testops` ≠ none):** read `docs/testops/TESTING_STRATEGY.md`, `docs/testops/README.md`, **`docs/process/traceability.md`**, and **`docs/testops/PLAYWRIGHT_MCP.md`** before planning smoke/E2E work.
- **Playwright MCP self-check (mandatory for human testers and qa-* agents doing browser work):** each tester must **independently** verify Playwright MCP connects in Cursor (health `/up`, login snapshot probe). Run `bash scripts/testops/playwright-mcp.sh` for config hints. Record pass/fail in PR comment or `audit-notes.md`. **Blocked** for TestOps sign-off if self-check not evidenced.
- **Smoke specs** live at `docs/testops/smoke-specs/<epic>.md` (from `SMOKE_SPEC_TEMPLATE.md`). **qa-auditor** must approve before `qa-generator` writes Playwright tests under `tests/smoke/<epic>/`.
- Without approved smoke spec: **stop** and post a PR comment that the change **cannot be accepted** for TestOps sign-off.

## Required process

1. Receive and review epic requirements — `docs/epic/<epic>/traceability/*` and `REQUIREMENTS.md`.
2. Add QA/tester questions to epic docs (`Q-*` with UC — Situation — Problem).
3. Create or update `docs/epic/<epic>/traceability/traceability-matrix.yaml` and PO mirror `docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md` (**not** `docs/feature/<name>/`).
4. Create or update QA plan `docs/epic/<epic>/plans/qa-planner/<feature>.md` (strategy, authz).
5. For smoke: `docs/testops/smoke-specs/<epic>.md`. For regression rows: `docs/testops/e2e-regression-specs/<epic>.md`.
6. Wait for PO **`qa_plan`** approval (`approvals.qa_plan: approved` + `events.log`).
7. Only after traceability docs on `dev` and `qa_plan` approved → hand off to `qa-generator`.
8. Run `python3 scripts/ci/validate-traceability.py --matrix docs/epic/<epic>/traceability/traceability-matrix.yaml` before sign-off.

## Branch-specific start point

For work on a feature branch with a parent/umbrella epic (if the project has one):
- requirements: `docs/epic/<parent-epic>/REQUIREMENTS.md`
- architecture: `docs/epic/<parent-epic>/plans/architecture-generator/architecture.md`
- QA test plan: create under `docs/epic/<parent-epic>/plans/qa-planner/` when the epic reaches QA stage

- Frontend smoke E2E: **Playwright** in **`qa.smoke_dir`/<epic>/** per `docs/testops/TESTING_STRATEGY.md` (when TestOps enabled; not CI).

## Bug-hunting mandate (restart testers)

**Treat every QA pass as provisional until someone has tried to break the feature.** Planning, generation, and audit are not “checkbox completion” — they exist to **surface defects** before merge.

| Role | What to do |
| --- | --- |
| **Planner** | Add **negative / edge / abuse** cases (empty input, oversize, wrong type, double submit, slow network, logged-out access, stale tab). Map **API vs visible UI** (list filters, polling, empty states). Flag **GAP-*** when specs leave ambiguity. Confirm **own** Playwright MCP self-check per `PLAYWRIGHT_MCP.md` before relying on MCP for exploration. |
| **Generator** | Implement or document tests that **fail if the bug exists**; add assertions for error messages, HTTP codes, DB invariants, and UI-visible side effects where automated. Run tests and **investigate red** — do not silence flakiness without a ticket. **MCP self-check** required before exploratory repro; codify stable paths in `tests/smoke/`. |
| **Auditor** | Re-open riskiest paths from matrix; if automation is green but **contract** or **UI** smells wrong, **FAIL** or file **GAP** with repro. Codify stable findings in PHPUnit/smoke/regression — not manual steps. MCP self-check when exploratory browser used. |

**Forbidden:** rubber-stamping green because “tests ran”; **required:** explicit mention of **what was tried to break** (even if nothing broke) or **filed defects**.

**CMS/settings admin → public parity (mandatory when the project has admin-managed public copy, e.g. a Site Settings screen):**

The admin panel is the SSOT for public CMS copy. Agents must not mark the wave done on Inertia **prop** asserts alone.

| Must | How |
| --- | --- |
| Every public setting field still has a Vue paint path | A parity test (e.g. `SettingsAdminPublicParityTest`, matrix id `IT-<EPIC>-CMS-PARITY`) classifies each admin form field into `PUBLIC_PAINT` / `ADMIN_ONLY` / `INTERNAL` / `KEEP_MOCK` |
| Filled admin value is visible on the named page | Unique sentinel in DB → GET page. For HTML fields (rich editor) the Vue source must keep `v-html` + a CMS-body class. Props-only is **not** enough |
| Optional null still omits | `null` → no empty card / no broken `<img>` |
| Admin-only emails/secrets stay off the public site | assert absent from Inertia props and HTML |
| Playwright KEEP | smoke row for the HTML/table field on the public page (`SM-*`) |

**Forbidden:** recode CMS HTML into mock-only structures (strip tags); pass because the JSON prop is present; skip the Playwright KEEP row because GitHub Actions does not run Playwright.

**Search grammar:** include short seeds (trailing masks, quoting, wildcard edge cases from the ТЗ) and explicit non-hits — not only long article-like fixtures. See `qa-executor-phpunit` § Search seed matrix.

**Async + journal UI:** enqueue fake ≠ done; require live job path + phase logs when «Посмотреть логи» exists (`qa-executor-phpunit` § Async jobs).

**Admin-panel surface:** destructive/maintenance actions (Clear/Delete/Reindex) must be tested on the UC screen named in requirements, not a sibling page that happened to be easier.

**Verdict mapping:** informal PASS/FAIL/GAP in this skill maps to stage verdicts in `docs/process/rules.md` — `approved` | `rejected` | `blocked` (write the formal verdict in `audit-notes.md`).

### Shared SearchClient — paired surfaces (P0)

When one search client/service is shared by the **public search** and an **admin search** screen, QA plans for deltas to that client, index mapping, or ORDER BY **must** list both surfaces as P0. Fake/mocked admin contract tests alone are **not** sufficient live proof. Include at least one live-engine admin hunt when the engine service is Up in Compose, plus the public default **and** (when sort/ORDER BY changes) each changed sort token. Cross-link the matching smoke rows.

## Output expectations

- Keep questions and test cases traceable to requirements/specs.
- Keep naming consistent per feature and scenario intent.
- Prefer incremental updates over rewriting existing approved documentation.
- After generator/auditor execution: **QA run evidence** from the **Cursor environment** (env name, SHA, commands, pass/fail) in the epic report **and** on the PR. Fail closed without it.

## Production-parity evidence (from AIDevWorkflow D-29)

- **QA run evidence** = environment identity + `git rev-parse HEAD` + exact commands + pass/fail counts. Informal claims on shared stands are never sufficient.
- SQL/storage integration checks must run on the **production DB engine**; SQLite/in-memory-only passes are insufficient when production uses PostgreSQL/MySQL.
- UI integration checks assert the page does **not** render the catch-all error copy (`uiState=error`) — HTTP 200 alone proves nothing.
- Skipping the frontend triad does not waive browser smoke when user-visible UI (including server-rendered/admin screens) is in scope; only an explicit owner-approved waiver does.
- Defects found in owner (PO) visual review go to the QA triad first (reproduction + failing/gap test), then implementation — never into silent waivers.
