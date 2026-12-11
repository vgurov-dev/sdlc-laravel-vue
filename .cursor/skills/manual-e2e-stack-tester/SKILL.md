---
name: manual-e2e-stack-tester
description: >-
  Exploratory browser QA via Playwright MCP against a running Docker Compose stack.
  Not sign-off evidence — use to find bugs and repro; codify stable paths in PHPUnit/smoke/regression.
  Not tied to a single feature.
---

# Exploratory stack browser QA (Playwright MCP)

## When to use

- **Exploratory** verification when automation is insufficient to reproduce a bug.
- **`qa-planner` / `qa-generator` / `qa-auditor`** triage — **not** a substitute for matrix rows.
- Routes and AC from **`docs/modules/<module>/`** only — do not invent URLs.

## What this skill is **not**

- **Not** manual MS-* sign-off — all coverage must be automated or waived in matrix.
- **Not** ReportPortal evidence.
- **Not** a replacement for PHPUnit or approved Playwright suites.

## Prerequisites

1. **`.cursor/skills/docker-compose-runtime-preflight/SKILL.md`** — stack up.
2. **`scripts/dev/playwright-mcp.sh`** self-check on **your** machine before claiming browser coverage.

## Workflow

1. Reproduce issue via MCP (snapshot, navigate, click).
2. File **GAP-*** or defect with steps.
3. **Codify** fix verification in `src/tests/Feature/` or `tests/smoke/` / `tests/e2e/` — close the loop in matrix.

## Evidence

- Short log in PR comment or `verdicts.yaml` (date, URL, outcome).
- Exploratory PASS does **not** satisfy P0 matrix or TestOps sign-off.

## QA auditor

**Do not** require manual MS-* execution. **Do** require matrix automation or waiver. MCP notes are supplementary only.
