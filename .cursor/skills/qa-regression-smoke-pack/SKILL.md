---
name: qa-regression-smoke-pack
description: Maintain a compact regression smoke pack for feature-critical flows. Prioritizes fast, stable checks that detect high-impact regressions early.
---

# QA Regression Smoke Pack

## When to use this skill

Use when validating that recent changes did not break critical user flows, especially before handoff or release-like checkpoints.

## Applicability formula

- **When to apply:** after implementation of feature slices or before integration/review handoff.
- **Must:** define and run a minimal critical-flow test subset with clear rationale.
- **Must not:** attempt full exhaustive regression in every iteration.
- **Done when:** smoke subset passes and uncovered high-risk areas are explicitly listed.
- **If conflict:** project pipeline gates and approved QA plan define minimum obligations.

## Smoke pack design rules

- Keep pack small, deterministic, and fast.
- Include at least one scenario for each critical business outcome.
- Prefer tests with low fixture complexity and high defect-detection value.
- Reuse existing stable tests before adding new broad suites.
- CMS-parity KEEP: rich-HTML admin fields painted on public pages get a Playwright `SM-*` row; the PHPUnit parity test (`IT-<EPIC>-CMS-PARITY`) is the CI lock because Playwright is not in GitHub Actions.
- **Testers:** before expanding or signing off smoke, confirm **Playwright MCP self-check** (`docs/testops/PLAYWRIGHT_MCP.md`) on your workstation when browser exploration is part of the pack review.

## Acceptable / Unacceptable examples

- **Scope**
  - Acceptable: 5-12 high-signal tests covering top business paths.
  - Unacceptable: 150-test "smoke" suite that is too slow to run frequently.
- **Stability**
  - Acceptable: deterministic data setup and explicit assertions.
  - Unacceptable: flaky tests relying on ordering/timing assumptions.
- **Risk visibility**
  - Acceptable: report what smoke does not cover.
  - Unacceptable: "all good" without disclosing uncovered risk zones.

## Borderline cases to flag explicitly

- Smoke tests pass but non-critical suites are red: report release risk by impact/severity.
- New feature touches shared core flow: expand smoke set temporarily and note retirement criteria.
- Runtime pressure: propose tiering (`PR smoke` vs `full nightly`) instead of dropping critical checks.

## Critical paired pack — shared search (mandatory when the project has search on two surfaces)

Search is **key product functionality** when exposed on **both** a public and an admin surface. When a change touches any of:

- the search client / indexer / ORDER BY / sort-field whitelist
- the admin search service and its admin screen
- the public search mapper / result DTO shape

the smoke / live regression pack **must** include:

1. **Public** search happy path (default sort OK), and
2. **Admin** search happy path — admin smoke row and/or a live Feature test against the real engine, and
3. When touching engine ORDER BY / sort tokens: every changed public sort token.

**Forbidden:** ship search-client changes with public-only evidence while Admin stays Fake-only. A healthy `<search-service>` container ≠ Admin path proven.

## Acceptance and failure protocol (from AIDevWorkflow core policy)

- Selected scenarios maximize defect detection per execution cost; coverage rationale and omissions are documented; unstable checks have an owner and disposition.
- Report failures outside the pack by impact and severity and route unresolved release risk to `release-risk-closure`; never report "all good" without uncovered-risk disclosure.
- `rejected` when a smoke scenario fails or the pack omits a mandatory critical outcome; `blocked` when execution capability or environment is unavailable.
