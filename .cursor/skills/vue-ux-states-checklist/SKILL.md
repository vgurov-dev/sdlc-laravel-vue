---
name: vue-ux-states-checklist
description: Mandatory empty/loading/error/partial states per screen — checklist for frontend-planner and frontend-auditor.
---

# Vue UX States Checklist

## Per screen (P0)

| State | Required | UI pattern |
|-------|----------|------------|
| initial | yes | guide copy, no false loading |
| loading | yes | `UiSpinner`, disabled inputs |
| empty | yes | `UiEmptyState` |
| error | yes | `UiToast` / inline + preserved content |
| partial | if contract | skeleton or previous results |

## frontend-planner

Copy checklist into `frontend-plan.md` § UX states with route rows.

## frontend-auditor

Smoke each state on changed routes; missing P0 state → `rejected`.

## GAP-UI / MS-* workflow

After each milestone merge with UI: attach screenshot to QA evidence (`visual-verdict.md` or PR comment) even before full Playwright CI.
