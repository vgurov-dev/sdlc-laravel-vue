---
name: qa-e2e-browser-tests
description: Govern browser-level end-to-end testing with explicit stack/placement approval. Prevents ad-hoc framework introduction and enforces deterministic critical-flow checks.
---

# QA E2E Browser Tests

## When to use this skill

Use when browser-level user journeys must be verified (multi-step UI flows, cross-page state transitions, frontend-backend wiring).

## Prerequisite gate (mandatory)

Before writing E2E tests, confirm all of the following:

- **`docs/testops/TESTING_STRATEGY.md`** read and followed (TestOps v0.1).
- **Approved platform packet:** `docs/platform/plans/qa-planner/playwright-visual-gate-approval.md` (visual screenshots on PR).
- **Approved epic smoke spec** at `docs/testops/smoke-specs/<epic>.md` with **qa-auditor** sign-off (PR comment + doc header).
- **Approved stack (project):** Playwright — smoke `tests/smoke/<epic>/` (`@layer:smoke`); regression `tests/e2e/<epic>/` (`@layer:e2e-regression`).
- **Execution:** primary run in the **Cursor environment** on the PR branch (`make smoke` / `./scripts/testops/smoke-all.sh` against compose **in that env**). Shared VPS via `SMOKE_BASE_URL` is **optional extra**, never a substitute. Results may go to a local test-report service (e.g. ReportPortal, project `<project>`). **No E2E in GitHub Actions CI.** Attach **QA run evidence** (env name, SHA, commands, pass/fail) in the epic report **and** on the PR — otherwise `qa-auditor` → `blocked`.
- **Playwright MCP (exploratory):** default **Docker** (`make testops-cursor-ready`, `.cursor/mcp.json` → `:8931`). Host headed mode: `playwright-mcp.sh --host`. Each tester completes **mandatory self-check** in `docs/testops/PLAYWRIGHT_MCP.md`.

If any item is missing: **`blocked`** — comment on the PR that it **cannot be accepted** for TestOps sign-off. Do not invent stack/layout or write tests without approval.

## Applicability formula

- **When to apply:** E2E stack is approved and scenario needs browser-level confidence.
- **Must:** focus on critical user journeys, keep tests deterministic, run in the **Cursor environment**, attach **QA run evidence**.
- **Must not:** introduce new E2E tooling or CI wiring without approval; do not add Playwright E2E to GitHub Actions; do not treat shared VPS as the primary run.
- **Done when:** selected journeys pass in the Cursor env, **QA run evidence** is on the report and PR, and known gaps are documented.
- **If conflict:** approved project QA/process docs and user decisions have priority.

## E2E coverage priorities

- Authentication/session continuity across pages (if applicable).
- End-to-end happy-path for key business journey.
- At least one high-impact failure path visible in UI.
- Critical integration points (frontend action -> backend effect -> UI feedback).

## Acceptable / Unacceptable examples

- **Scenario quality**
  - Acceptable: 3-8 high-value deterministic flows with explicit assertions.
  - Unacceptable: many shallow click-through tests with weak assertions.
- **Data strategy**
  - Acceptable: controlled fixtures/setup and cleanup strategy **in the Cursor environment**.
  - Unacceptable: reliance on random shared environment state; skipping the Cursor-env run because compose is already up on the stand.
- **Failure diagnostics**
  - Acceptable: include actionable logs/screenshots where framework supports it.
  - Unacceptable: flaky failures with no debugging artifacts.

## Borderline cases to flag explicitly

- Frontend stack approved, CI not approved: allow Cursor-env TestOps run, mark CI E2E gating as **out of scope** (do not add Playwright to GitHub Actions).
- E2E failures only in slow environments: document reproducibility steps and stability mitigation options.
- Overlap with integration tests: keep only journeys that truly require browser-level confidence.
- PHPUnit `src/tests/Feature/` = **integration**; Playwright `tests/smoke/` = **smoke**; Playwright `tests/e2e/` = **e2e-regression** — do not duplicate integration in browser layers unless matrix requires visible proof.
- Shared VPS / staging compose: optional extra after the Cursor-env primary run; never the only evidence.

## TestOps references (optional — create these docs if you adopt TestOps)

- Strategy: `docs/testops/TESTING_STRATEGY.md`
- Local runbook: `docs/testops/LOCAL_DEV.md`
- **Playwright MCP (mandatory tester self-check):** `docs/testops/PLAYWRIGHT_MCP.md` — `scripts/testops/playwright-mcp.sh`
- Smoke spec template: `docs/testops/SMOKE_SPEC_TEMPLATE.md`
- Compose overlay: `docker-compose.testops.yml` + `.env.testops`
