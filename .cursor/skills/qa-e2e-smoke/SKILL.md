---
name: qa-e2e-smoke
description: Browser E2E with approved stack/placement (Playwright) and a compact regression smoke pack (SM-*) for feature-critical flows — deterministic, fast, no ad-hoc frameworks.
---

# qa-e2e-smoke

Consolidated skill (docflow v2 token hygiene). Sections below were separate skills: `qa-e2e-browser-tests`, `qa-regression-smoke-pack`.

## Part: qa-e2e-browser-tests

## QA E2E Browser Tests

### When to use this skill

Use when browser-level user journeys must be verified (multi-step UI flows, cross-page state transitions, frontend-backend wiring).

### Prerequisite gate (mandatory)

Before writing E2E tests, confirm all of the following:

- **`docs/testops/TESTING_STRATEGY.md`** read and followed (TestOps v0.1).
- **Approved platform packet:** `docs/platform/plans/qa-planner/playwright-visual-gate-approval.md` (visual screenshots on PR).
- **Approved epic smoke spec** at `docs/testops/smoke-specs/<epic>.md` with **qa-auditor** sign-off (PR comment + doc header).
- **Approved stack (project):** Playwright — smoke `tests/smoke/<epic>/` (`@layer:smoke`); regression `tests/e2e/<epic>/` (`@layer:e2e-regression`).
- **Execution:** primary run in the **Cursor environment** on the PR branch (`make smoke` / `./scripts/testops/smoke-all.sh` against compose **in that env**). Shared VPS via `SMOKE_BASE_URL` is **optional extra**, never a substitute. Results may go to a local test-report service (e.g. ReportPortal, project `<project>`). **No E2E in GitHub Actions CI.** Attach **QA run evidence** (env name, SHA, commands, pass/fail) in the epic report **and** on the PR — otherwise `qa-auditor` → `blocked`.
- **Playwright MCP (exploratory):** default **Docker** (`make testops-cursor-ready`, `.cursor/mcp.json` → `:8931`). Host headed mode: `playwright-mcp.sh --host`. Each tester completes **mandatory self-check** in `docs/testops/PLAYWRIGHT_MCP.md`.

If any item is missing: **`blocked`** — comment on the PR that it **cannot be accepted** for TestOps sign-off. Do not invent stack/layout or write tests without approval.

### Applicability formula

- **When to apply:** E2E stack is approved and scenario needs browser-level confidence.
- **Must:** focus on critical user journeys, keep tests deterministic, run in the **Cursor environment**, attach **QA run evidence**.
- **Must not:** introduce new E2E tooling or CI wiring without approval; do not add Playwright E2E to GitHub Actions; do not treat shared VPS as the primary run.
- **Done when:** selected journeys pass in the Cursor env, **QA run evidence** is on the report and PR, and known gaps are documented.
- **If conflict:** approved project QA/process docs and user decisions have priority.

### E2E coverage priorities

- Authentication/session continuity across pages (if applicable).
- End-to-end happy-path for key business journey.
- At least one high-impact failure path visible in UI.
- Critical integration points (frontend action -> backend effect -> UI feedback).

### Acceptable / Unacceptable examples

- **Scenario quality**
  - Acceptable: 3-8 high-value deterministic flows with explicit assertions.
  - Unacceptable: many shallow click-through tests with weak assertions.
- **Data strategy**
  - Acceptable: controlled fixtures/setup and cleanup strategy **in the Cursor environment**.
  - Unacceptable: reliance on random shared environment state; skipping the Cursor-env run because compose is already up on the stand.
- **Failure diagnostics**
  - Acceptable: include actionable logs/screenshots where framework supports it.
  - Unacceptable: flaky failures with no debugging artifacts.

### Borderline cases to flag explicitly

- Frontend stack approved, CI not approved: allow Cursor-env TestOps run, mark CI E2E gating as **out of scope** (do not add Playwright to GitHub Actions).
- E2E failures only in slow environments: document reproducibility steps and stability mitigation options.
- Overlap with integration tests: keep only journeys that truly require browser-level confidence.
- PHPUnit `src/tests/Feature/` = **integration**; Playwright `tests/smoke/` = **smoke**; Playwright `tests/e2e/` = **e2e-regression** — do not duplicate integration in browser layers unless matrix requires visible proof.
- Shared VPS / staging compose: optional extra after the Cursor-env primary run; never the only evidence.

### TestOps references (optional — create these docs if you adopt TestOps)

- Strategy: `docs/testops/TESTING_STRATEGY.md`
- Local runbook: `docs/testops/LOCAL_DEV.md`
- **Playwright MCP (mandatory tester self-check):** `docs/testops/PLAYWRIGHT_MCP.md` — `scripts/testops/playwright-mcp.sh`
- Smoke spec template: `docs/testops/SMOKE_SPEC_TEMPLATE.md`
- Compose overlay: `docker-compose.testops.yml` + `.env.testops`

## Part: qa-regression-smoke-pack

## QA Regression Smoke Pack

### When to use this skill

Use when validating that recent changes did not break critical user flows, especially before handoff or release-like checkpoints.

### Applicability formula

- **When to apply:** after implementation of feature slices or before integration/review handoff.
- **Must:** define and run a minimal critical-flow test subset with clear rationale.
- **Must not:** attempt full exhaustive regression in every iteration.
- **Done when:** smoke subset passes and uncovered high-risk areas are explicitly listed.
- **If conflict:** project pipeline gates and approved QA plan define minimum obligations.

### Smoke pack design rules

- Keep pack small, deterministic, and fast.
- Include at least one scenario for each critical business outcome.
- Prefer tests with low fixture complexity and high defect-detection value.
- Reuse existing stable tests before adding new broad suites.
- CMS-parity KEEP: rich-HTML admin fields painted on public pages get a Playwright `SM-*` row; the PHPUnit parity test (`IT-<EPIC>-CMS-PARITY`) is the CI lock because Playwright is not in GitHub Actions.
- **Testers:** before expanding or signing off smoke, confirm **Playwright MCP self-check** (`docs/testops/PLAYWRIGHT_MCP.md`) on your workstation when browser exploration is part of the pack review.

### Acceptable / Unacceptable examples

- **Scope**
  - Acceptable: 5-12 high-signal tests covering top business paths.
  - Unacceptable: 150-test "smoke" suite that is too slow to run frequently.
- **Stability**
  - Acceptable: deterministic data setup and explicit assertions.
  - Unacceptable: flaky tests relying on ordering/timing assumptions.
- **Risk visibility**
  - Acceptable: report what smoke does not cover.
  - Unacceptable: "all good" without disclosing uncovered risk zones.

### Borderline cases to flag explicitly

- Smoke tests pass but non-critical suites are red: report release risk by impact/severity.
- New feature touches shared core flow: expand smoke set temporarily and note retirement criteria.
- Runtime pressure: propose tiering (`PR smoke` vs `full nightly`) instead of dropping critical checks.

### Critical paired pack — shared search (mandatory when the project has search on two surfaces)

Search is **key product functionality** when exposed on **both** a public and an admin surface. When a change touches any of:

- the search client / indexer / ORDER BY / sort-field whitelist
- the admin search service and its admin screen
- the public search mapper / result DTO shape

the smoke / live regression pack **must** include:

1. **Public** search happy path (default sort OK), and
2. **Admin** search happy path — admin smoke row and/or a live Feature test against the real engine, and
3. When touching engine ORDER BY / sort tokens: every changed public sort token.

**Forbidden:** ship search-client changes with public-only evidence while Admin stays Fake-only. A healthy `<search-service>` container ≠ Admin path proven.

### Acceptance and failure protocol (from the upstream framework core policy)

- Selected scenarios maximize defect detection per execution cost; coverage rationale and omissions are documented; unstable checks have an owner and disposition.
- Report failures outside the pack by impact and severity and route unresolved release risk to `release-risk-closure`; never report "all good" without uncovered-risk disclosure.
- `rejected` when a smoke scenario fails or the pack omits a mandatory critical outcome; `blocked` when execution capability or environment is unavailable.
