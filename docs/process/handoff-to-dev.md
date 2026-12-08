# Handoff to developers — traceability

Short memo for backend/frontend work per epic. Full process: `docs/process/traceability.md`. QA gate / **PO eye** / impl vs TestOps docs: `docs/process/pipeline.md`.

## Before you code

1. **Traceability docs merged to `dev`** (`docs/epic/<epic>/traceability/*` — PO sanity on docs PR done).
2. **`approvals.qa_plan: approved`** in `pipeline/state.yaml` (PO mirror: `docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md` aligned with matrix — **not** `docs/feature/<name>/`).
3. Read `traceability-matrix.yaml` — FR/UC/BR IDs are the contract.
4. **Do not** mix docs and code in one PR before docs are merged.
5. **Do not** stuff TestOps SM specs into the impl PR — separate **TestOps docs PR** from `dev`; Playwright code after PO `qa_plan`.

## Impl PR rules

| Rule | Why |
| --- | --- |
| Branch `feature/<epic>-impl-d152` (or agreed name) | Isolated from docs PR |
| Tag tests: `epic:`, `tier:`, `uc:` / `br:`, `semantic:`, `delta:` | ReportPortal + matrix |
| Playwright: `@layer:smoke` or `@layer:e2e-regression` in `test.describe` | Smoke → `tests/smoke/`; regression → `tests/e2e/` |
| PHPUnit Feature-directory tests: `@layer:integration` when tagged (not `@layer:feature`) | Process layer is `integration`; path stays `src/tests/Feature/` |
| `integration` tests → primary `uc:`; API JSON → `br:` | QA convention |
| `delta:none` unless QA filed `scope` change | PO → `approved` |
| Run `validate-traceability.py` on epic matrix | CI gate |
| **Primary test run in Cursor environment** on the PR branch; attach **QA run evidence** (env name, SHA, commands, pass/fail) on the epic report **and** the PR | `qa-auditor` fail-closed; «прогнали на стенде» is not evidence |
| Shared VPS / staging compose is optional extra | Never a substitute for the Cursor-env run |
| Do **not** require Playwright E2E in GitHub Actions | CI stays PHPUnit unit/integration (+ Vite/process). **Not** a skip of Playwright from increment DoD |
| Do **not** stuff TestOps SM specs into this PR | Separate **TestOps docs PR** from `dev`; qa-generator after PO `qa_plan` |
| SQL-touching **integration** tests (`src/tests/Feature/`): run or prove on **pgsql**; Livewire/UI: `assertDontSee` catch-all error copy | sqlite + HTTP 200 miss production UI errors (`pipeline.md` § SQL Feature tests) |
| Leave the PR open for **PO eye** on user-visible admin/public UI | Delivery gate; orchestrator does not merge while PO eye or its blockers remain |
| Admin-panel (Filament) cards: assert **redirect URL** after archive/restore/wipe/cancel | ADM-LIFE in `docs/process/admin-panel-screens.md` — toast-only is a fail |
| Admin lists: 1:1 columns `sortable()`; stacked cells not | ADM-SORT; etalon list KEEP |
| Admin type: one font family, one scale per sibling header row | ADM-TYPE; visual-qa rejects mixed fonts |
| Admin CMS-content lists (news, pages, menu…): same chrome | ADM-CMS-LIST; hunt siblings before PO eye |
| Admin view/edit cards share header actions; view may add Edit | ADM-CARD in `docs/process/admin-panel-screens.md` |

## Source of truth

**Documentation** defines behavior. Code disagrees with approved UC/BR → fix **code**, unless QA opens `Q-*` / `GAP-*`.

**Coverage:** automated tests or matrix `waiver` only — no manual MS-* as sign-off. Primary execution of those tests is the **Cursor environment**; CI and VPS do not replace it. Playwright `SM-*` (including Filament admin) is increment DoD when `browser_smoke` is required — default on `standard`/`critical` with any user-visible UI. GAP-UI screenshots do not replace them. `frontend: skipped` = Vue triad N/A only — **not** an SM off-ramp. Skip SM only via `browser_smoke: skipped` + **explicit PO ok** + matrix waiver.

**PO-found defects** on the impl branch: they are bugs. QA triad first, then Dev — not a new waiver.

## Archive

Superseded specs live in `docs/epic/archive/<epic>/` — **do not** implement from archive paths.

## Questions

Blockers → `Q-*` in docs PR; tag tests `delta:blocker` + `ref:Q-*`.

Detail: `docs/process/traceability.md`.
