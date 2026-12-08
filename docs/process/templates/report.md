# REPORT — `<epic>`

**Lane:** `fast|standard|critical`  
**Status:** `done` | `blocked`  
**Date:** `<ISO-8601>`

## Summary

One paragraph: what shipped, target branch, PR links.

## Auditor closure

| Stage | Verdict | Evidence |
| --- | --- | --- |
| release | `approved` | `plans/release-auditor/audit-notes.md` |

## Residual risks

| ID | Risk | Disposition (`accepted` \| `mitigated` \| `blocked`) |
| --- | --- | --- |
| — | — | — |

## PR / integration

- Branch → `dev`
- CI green (PHPUnit unit/integration + Vite/process — **not** Playwright E2E; CI-optional ≠ increment DoD)
- **PO eye** (user-visible admin/public UI): pending / passed / n/a
- **QA run evidence** (Cursor environment, required):

| Field | Value |
| --- | --- |
| Environment name | |
| Git SHA | |
| Commands | |
| Pass/fail | |

Informal «прогнали на стенде» is not evidence. Shared VPS/staging is extra. Same pack must appear on the PR (comment or body).
