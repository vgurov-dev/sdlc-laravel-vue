# Pipeline

How features move through triad roles under `docs/epic/<epic>/`.

**Configure lanes and gates:** `docs/process/config.yaml`  
**Role skills and verdict rules:** `docs/process/rules.md`  
**Language and boundaries:** `docs/process/glossary.md`, `docs/process/context-map.md`  
**Traceability (docs-first):** `docs/process/traceability.md`  
**Control plane:** **Orchestrator (control plane)** below — GitHub queue, QA reporting, **PO eye**, Playwright DoD vs CI. Same pipeline, not a second process.

---

## Traceability — docs-first gate

For epics with full traceability (`docs/epic/<epic>/traceability/`):

1. **Docs PR** merges to `dev` first — **no** `src/**` in that PR.
2. Docs PR deliverable = **requirements stage**: `requirements-generator` output + **`requirements-auditor` → `approved`** before merge (hard gate for architecture).
3. **Impl PR** only after docs merged; code follows approved matrix. Keep **impl PR** and **TestOps docs PR** separate (see **Impl PR vs TestOps docs PR**).
4. **P0 gate:** `validate-traceability.py` green + tests green + no uncovered P0. User-visible admin/public UI also needs **PO eye** before merge.
5. **Delta:** `delta:scope` during QA → PO approves → `delta:approved`.
6. **Archive:** superseded `traceability/` (+ optional `plans/`) → `docs/epic/archive/<epic>/<YYYY-MM-DD>/`; append `events.log` note `traceability_archived | <epic> | path=archive/...`.
7. **Close-and-compact:** after `status: done` (or a paused program increment), keep living SSOT in `docs/epic/<epic>/`; move `remainder-*`, `audit-notes-0.*`, processed increment packets to archive. See **Close-and-compact** below.

Developers: `docs/process/handoff-to-dev.md`.

---

## Triad

Each domain runs:

| Role | Job |
| --- | --- |
| `planner` | Plan and boundaries |
| `generator` | Artifacts and code |
| `auditor` | Gate: `approved` \| `rejected` \| `blocked` |

Control plane: `pipeline-orchestrator` — feature delivery (queue, reports, gates), not only epic `current_stage`. Same `config.yaml`. See **Orchestrator (control plane)**.

Stage order and lane matrix: **`config.yaml`**. Terms: **`glossary.md`**.

---

## Orchestrator (control plane)

`pipeline-orchestrator` is the control plane for **feature delivery**. Advancing `current_stage` in `state.yaml` is one duty, not the whole role. Grok / Delivery plays this role for the PO. Do **not** invent a second pipeline.

| Duty | Rule |
| --- | --- |
| Epic state | Only this role advances `current_stage`; appends `events.log`. Next wave: `python3 .cursor/scripts/next-wave.py --epic <epic>` (deterministic, from `config.yaml` + `state.yaml` + `events.log`). |
| GitHub **orchestrator** queue | Issues labeled `orchestrator`. **Chunk** the queue — one cone / related set per wave. Do **not** dump all issues at once. |
| Daily report | On **orchestrator-labeled feature PRs** only: essence, gaps, QA completeness, agent learnings. Other PRs are out of scope. |
| GitHub status | Issues have **no Status field**. In Progress = a **comment on the issue**, not a Projects board column. |
| Close | Do **not** close GitHub issues without explicit PO yes. |
| Merge | Do **not** merge feature PRs while **PO eye** is pending or open blockers from that review remain. |
| Pre-merge full regression | Before merge (PO command or default at `ready_po_eye` for impl PRs with `src/**`): run **full** `docker compose exec app php artisan test --compact`. **Signal every failure** (name + log path + classification: pack-related vs pre-existing). Do **not** claim green if the suite is red. Evidence under `docs/epic/<epic>/plans/qa-generator/` or `/opt/cursor/artifacts/`. |
| QA triad | Reports to the orchestrator: `qa-planner` → PO `qa_plan` → `qa-generator` → `qa-auditor`. Orchestrator opens each step. |
| PO-found defects | Route to **QA first** (triad), then Dev. They are **bugs**, not waivers. |
| Waivers | Frontend skip / Filament skip / historical SM-not-blocking waivers are **not** a DoD off-ramp without **explicit PO ok**. |

---

## Roles (must / must not)

| Role | Must | Must not |
| --- | --- | --- |
| Orchestrator | Chunk queue; daily feature-PR report; route PO defects QA→Dev; advance `current_stage` | Close issues without PO yes; merge while PO eye / review blockers open; dump the whole GitHub queue |
| Planner | Bounded plan, explicit prerequisites | Generator-owned deliverables |
| Generator | Outputs + evidence links | Self-approve quality |
| Auditor | Independent verdict + `audit-notes.md` | Patch generator output or resolve product conflicts |

---

## Stage matrix

Each row is one **stage** (triad pod). IDs match `config.yaml` and agent names.

| Stage | Planner | Generator | Auditor checks |
| --- | --- | --- | --- |
| intake | bootstrap, lane | `pipeline/state.yaml`, `events.log` | ready for requirements |
| requirements | UC/FR/NFR/AC plan | `REQUIREMENTS.md` + `traceability/*` | traceability, completeness |
| architecture | alternatives, criteria | `architecture.md`, 1/5/15 RPS | viability, dependencies |
| design | UI scope, figma branch, regions/states/tokens + **screen-recipe** + stress-state matrix | design artifacts + no-figma spec + `screen-recipe.md` with UI-IDs (+ `figma-kit-map.md` on figma branch) | requirements ↔ design; spec DC-AUD; P0 states; **recipe rows** with UI-ID + text budget; kit checklist per row; **UX-H + UX-CR-01…06** (prompt, not CI) |
| contracts | decomposition, data concepts from FR | API/DB/Inertia docs + `traceability/data-spec.yaml` | ambiguity, implementability; `validate-data-spec --mode=plan` green |
| infrastructure | platform scope, profiles | Compose, CI, deploy scripts | INF-* evidence, spec sync |
| backend | impl plan | Laravel code, migrations | contracts, DB safety, tests |
| frontend | impl plan bound to design-spec **and screen-recipe** | Vue/Inertia UI with `data-ui` ids | contracts, state matrix, build/smoke, **ui-probes UIP-01…04** (deterministic) |
| qa | strategy, matrix | tests, automation | coverage, automated smoke/regression |
| runtime | verification scope | compose checks | full stack health |
| acceptance | checklist frozen right after requirements-auditor (early planner) | evidence per checklist row on the stand | ACA-01…05; zero P0 `not_verified`/`not_implemented` (`docs/process/acceptance.md`) |
| release | closure checklist | `REPORT.md` | unresolved risks |

**Parent remaining (`<parent-epic>`).** `docs/epic/<parent-epic>/REQUIREMENTS.md` = remaining + решения PO (пишет SA; чат не SSOT). ТЗ = formulation, не перенумеровывать FR. Child remainder = coverage, не вторая очередь. `pipeline: done` ≠ модуль ТЗ закрыт. Конфликт: parent remaining побеждает child remainder; ТЗ побеждает child FR-каталог. Триада requirements не планирует / не генерирует / не аудирует leftover scope без строки в parent (кроме нового `src` vs ТЗ — тогда строка в parent).

---

## Artifacts

| Path | Owner |
| --- | --- |
| `docs/epic/<epic>/REQUIREMENTS.md` | requirements-generator |
| `docs/epic/<epic>/pipeline/state.yaml` | orchestrator |
| `docs/epic/<epic>/pipeline/events.log` | orchestrator (append-only) |
| `docs/epic/<epic>/traceability/traceability-matrix.yaml` | requirements → qa-planner (SSOT) |
| `docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md` | qa-planner (PO mirror for `qa_plan`) |
| `docs/epic/<epic>/plans/qa-planner/` | qa-planner — **canonical QA plans only** (not `docs/feature/<name>/`) |
| `docs/epic/<epic>/plans/<domain>-<role>/` | triad role |
| `docs/epic/<epic>/plans/design-generator/screen-recipe.md` | design-generator (**canonical**, the only recipe path) |
| `docs/epic/<epic>/traceability/data-spec.yaml` | contracts-generator (`docs/process/data-spec.md`) |
| `docs/epic/<epic>/plans/acceptance-planner/acceptance-checklist.md` | acceptance-planner (frozen scope contract) |
| `docs/epic/<epic>/plans/acceptance-generator/acceptance-report.md` | acceptance-generator (evidence per row) |
| `docs/epic/<epic>/plans/design-generator/figma-kit-map.md` | design-generator when branch `figma` |
| `docs/epic/<epic>/plans/<domain>-auditor/audit-notes.md` | auditor |
| `docs/epic/<epic>/REPORT.md` | release-generator |
| `docs/epic/<epic>/plans/backend-planner/` | backend-planner (must include Bruno section: handle table or `n/a`) |
| `api/bruno/` | backend-generator (living HTTP poke collection + README inventory; not per-epic) |

Templates: `docs/process/templates/`.  
Work-plan templates (QA, backend, …): `docs/templates/<domain>-<role>/`.

**Canonical QA plans:** `docs/epic/<epic>/plans/qa-planner/` only. **Deprecated:** `docs/feature/<name>/plans/qa-planner/` — old tree; do not create; not SSOT .

Update plans in place (Revision block). No `second-cycle/` trees unless requested. No parallel `remainder-*` / `audit-notes-0.*` copies in the live epic — those belong in `docs/epic/archive/<epic>/<date>/` after the increment ships.

---

## Close-and-compact

After `release-auditor` → `approved` and `status: done` (or a program epic paused between increments):

**Keep in `docs/epic/<epic>/`:**

- `README.md`, `REQUIREMENTS.md`, `REPORT.md`
- `pipeline/state.yaml`, `pipeline/events.log` (append-only)
- `traceability/` (living product SSOT — do not delete on compact)
- Canonical triad files: `plans/<domain>-planner/`, `plans/<domain>-generator/` contracts/architecture/design-spec, `plans/<domain>-auditor/audit-notes.md` (no version suffix)

**Move to `docs/epic/archive/<epic>/<YYYY-MM-DD>/`:**

- `remainder-*`, `*-0.2.0.md`, `audit-notes-0.*.md`, polish increment packets
- Processed `inbox/` items (leave 1–2 live inputs if the program continues)
- `events.log.snapshot-*`

**Do not:** create `plans/second-cycle/` or a second full triad tree for the next increment. New increment = Revision block on the canonical file, or new inbox + `pipeline_reopened`.

`events.log`: `plans_compacted | <epic> | path=archive/<epic>/<date>/`.

CI (`validate-pipeline-auditors.py`) reads canonical `audit-notes.md` and `state.yaml`. Versioned extras are not required. `docs/epic/archive/` is outside epic scope.

---

## Auditor gate

1. Generator done → auditor runs (required domains per `config.yaml` + active lane).
2. Write `audit-notes.md` per `docs/process/templates/audit-notes.md`.
3. `approved` only with evidence; missing runtime/UI → `blocked`. For **qa-auditor**, missing **QA run evidence** from the **Cursor environment** (glossary) → `blocked` (informal «прогнали на стенде» is not evidence).
4. Unresolved product conflict → `blocked`.
5. Log: `stage_done | <domain>-auditor | verdict=<approved|rejected|blocked>`.
6. Next domain only after `verdict=approved`.

Epic `done` only after `release-auditor` → `approved`.

### Dispatch waves

Orchestrator advances **one wave** at a time:

- **Serial between orders** (intake → requirements → … → release).
- **Parallel within an order** when `config.yaml` sets `parallel_with` — backend and frontend (order 7) may run in the same wave.
- **Infrastructure (order 6)** runs after contracts when in epic scope; opens before backend/frontend.
- **Bootstrap lane** uses `order_overrides.bootstrap` — infrastructure at order 4 (after architecture); contracts/backend/frontend share order 5; qa 6; runtime 7; acceptance 8 (optional); release 9. `design` is `skipped` (never dispatched).
- **QA (order 8)** opens only after both implementation domains in scope have `*-auditor` → `approved`. Bootstrap lane: qa at order 6 after implementation wave when in scope.
- **Acceptance (order 10)** — after runtime, before release (11). Its planner is an **early planner** (`planner_after: requirements`): `next-wave.py` adds `acceptance-planner` to the current wave as soon as `requirements-auditor` is approved, so the checklist is frozen before design/implementation start.

Lane (`fast` | `standard` | `critical` | `bootstrap`) controls which stages are `required` / `optional` / `scope` / `skipped`. Global `hard_gates` apply to every lane; lane-scoped gates (`lane: bootstrap`, or `lanes: [..]`) add lane-only ordering (bootstrap: infrastructure after architecture, runtime after infrastructure-auditor; fast/standard/critical: backend after contracts-auditor, which carries the data-spec plan check).

---

## Status enum

`archived` | `blocked` | `draft` | `awaiting_approval` | `executing` | `verification` | `done` | `failed`

Terminal: `done`, `blocked`, `failed`, `archived`.

---

## Handoff

See `docs/process/templates/handoff.md`.

---

## QA plan gate (`qa_plan`)

Before opening **`qa-generator`** (or any QA implementation wave):

1. `docs/epic/<epic>/traceability/traceability-matrix.yaml` exists and `validate-traceability.py` passes.
2. `docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md` mirrors P0 rows (PO-readable). Do **not** keep a second copy under `docs/feature/<name>/`.
3. `approvals.qa_plan: approved` in `state.yaml`.
4. `events.log` contains: `approval_granted | qa_plan | actor=product_owner`.

Lane **`bootstrap`:** `qa_plan` is **required** (do not set `skipped`).

Flow: **`qa-planner` → PO (`qa_plan`) → `qa-generator` → `qa-auditor`**. The triad **reports to the orchestrator** (opens each step; auditors hand off back). `qa-generator` (including Playwright code) does **not** start until `approvals.qa_plan: approved`.

Smoke-spec / e2e-regression-spec detail rows with `layer: smoke` or `layer: e2e-regression`; PO approves the traceability package, not a separate smoke approval universe.

**Waivers are not a DoD off-ramp.** `scope_overrides.frontend: skipped` means **Vue/Inertia triad N/A** — it does **not** waive Playwright. Filament admin UI is delivered by **backend** (+ design light) and still needs browser smoke when user-visible. Skip Playwright SM only with `scope_overrides.browser_smoke: skipped` + **explicit PO ok** + matrix waiver. Historical «Playwright SM not blocking» rows need the same. Orchestrator must not treat frontend-skip as a standing SM exemption.

**PO-found defects** on user-visible admin/public UI: orchestrator routes them to the **QA triad first**, then Dev. Record as bugs (GAP/Q with repro), not as new waivers.

---

## Impl PR vs TestOps docs PR

Keep them **separate**. Do not stuff smoke/e2e specs into the impl PR.

| PR | From | Contains | Does not |
| --- | --- | --- | --- |
| **Impl** | after traceability on `dev` | `src/**` (and PHPUnit that belongs with that code) | Playwright specs / SM-* docs |
| **TestOps docs** | `dev`, **docs-only** | `docs/testops/smoke-specs/`, `e2e-regression-specs/`, matrix SM rows, `qa-planner` mirrors | Playwright **code**; product `src/**` |
| **Playwright code** | after PO `qa_plan` on those SM rows | `tests/smoke/<epic>/` (qa-generator) | Specs that were not approved |

Wave pattern: impl ships first; SM specs land in a later docs-only PR from `dev`; qa-generator writes Playwright **after** the spec is approved. Do not merge specs into an open impl PR to “save a branch.”

---

## QA execution: Cursor environment first

**Primary run** for PHPUnit (`src/tests`) and approved Playwright smoke (`tests/smoke/<epic>/` as specified by the epic QA plan): **Cursor environment** (Cloud Agents / Cursor env for this repository) on the **PR branch**. Bring Compose up in that environment. Do **not** skip because compose is already up on a shared stand or VPS.

**Required evidence** (epic QA report — `plans/qa-auditor/audit-notes.md` and/or `REPORT.md` — **and** a PR comment or PR body section):

| Field | What to record |
| --- | --- |
| Environment name | Cursor env / Cloud Agent workspace name |
| Git SHA | `git rev-parse HEAD` on the PR branch |
| Commands run | e.g. `docker compose exec app php artisan test --compact …`, `make smoke-epic EPIC=…` |
| Result | pass/fail counts or log excerpt |

Without this pack, `qa-auditor` → **`blocked`** (or `rejected` if a run existed but was only informal). «Прогнали на стенде» is **not** evidence.

**Shared VPS / docker compose on staging** is optional extra (operator health, extra smoke). It never replaces the Cursor-env primary run.

**CI:** GitHub Actions stays light — PHPUnit unit/integration (and Vite/process jobs). **Do not** require Playwright E2E in GitHub Actions. That CI rule is **not** permission to skip Playwright from increment **DoD**.

**DoD (going forward):** Playwright / TestOps `SM-*` — including **Filament admin** — is part of QA preparation and increment DoD when **any** user-visible UI (Filament **or** Vue) is in the wave on `standard`/`critical`. Scope key: `browser_smoke` (default **required**). `frontend: skipped` ≠ SM off-ramp. GAP-UI screenshot evidence does **not** replace approved Playwright for Filament/admin P0. Specs = docs-only PR (above); generator waits on `qa_plan`. GitHub Actions still does **not** run Playwright E2E.

Lane **`bootstrap`:** BQA-* still runs in the Cursor environment; PHPUnit/Playwright remain N/A until the application exists (`qa-bootstrap-gate`).

---

## PO eye

PO visual check on the **impl PR branch** (local Compose or **Cursor environment**) is a **delivery gate** for user-visible **admin** and **public site**. Automated green (PHPUnit, CI, screenshots) does not replace it.

Orchestrator does **not** merge the feature PR while PO eye is pending or while blockers from that review are open.

### Pre-PO-eye consistency pack (mandatory for user-visible UI)

Hand the public site and admin panel to PO eye only after this pack is green. Same-PR extra work from the pack does **not** need a second PO OK.

1. **SA acceptance pack.** Requirements-generator writes numbered AC oracles from locked FR/UC. Orchestrator (or QA) **runs** them on the impl branch (PHPUnit / HTTP / browser as the AC names). Missing oracle → not ready for PO eye.
2. **Design verification checklist.** Design-planner writes a per-increment checklist (illustration **slots + alpha/JPG rules** when assets are in the wave, admin chrome if an admin panel is in the wave, sibling Vue tables, sibling admin CMS lists). Visual-qa-reviewer fills it before PO eye. Empty checklist → not ready. Geometry-only «pass» (aspect/`object-fit`/bytes) **is not** accepted: a pack that only checked geometry let paper backgrounds and recompressed rasters reach PO (durable lesson).
3. **QA triad.** `qa-planner` → `qa-generator` (tests) → `qa-auditor`. Then **SA + QA gap audit**: every in-scope AC has a test (or an explicit remaining/waiver). Gaps → generator extra work in the **same PR**, no extra OK.
4. **Admin regression.** If the wave touches the admin panel (Filament), run the targeted admin pack (`IT-ADM-*`, `SM-ADM-ACC-*` where they exist) **and** the full suite below.
5. **Sibling Vue `RECIPE-DATA-PANEL` density.** If the increment cites a compact / densify recipe, or ships any Vue data table, hunt **sibling tables (cart / orders / lists)** against the designated etalon table (a reference component such as `SearchResultsTable` / recipe `R-<LIST>-TABLE`): edge vs middle cell padding, `table-fixed` (no overflow-x scrollport unless the recipe documents why), header rhythm, the shared row component if the etalon uses it. Drift from what the recipe promised to match is a **pre-PO-eye reject**, not a PO find. Skill: `ux-heuristic-audit` UX-CR-04 + `visual-qa-gate`.
6. **Sibling admin CMS lists.** If the wave touches any resource in a CMS-like navigation group (news, pages, menu, vacancies…), hunt **at least two of them + one sibling** against the same chrome contract (shared list-table chrome, display timezone, wrap, icon row actions, «updated» column). The etalon list stays the glyph/chew reference — it is **not** the column set. Domain extras (e.g. a pages list without Create/Delete) stay. Visual reject if two CMS lists look like different products. `docs/process/admin-panel-screens.md` **ADM-CMS-LIST**.
7. **Illustration honesty.** When the increment ships rasters: PNG+WebP alpha in corners (except documented opaque slots), byte-for-byte vs the assets doc, no JPG except named photos, no build-time recompress. A checklist that only checks aspect ±2 % / `object-fit` / KB budget **fails closed**.

### Pre-merge full regression (mandatory)

Before merge of an **impl PR** that touches `src/**` (or when PO explicitly commands a full run):

1. `docker compose exec app php artisan test --compact` (full suite — not only focused ACC filters).
2. Persist log under `/opt/cursor/artifacts/` **and** a short evidence note in the epic `plans/qa-generator/` (or PR body).
3. If any test fails: **stop the green narrative**. Report:
   - exact failing test names;
   - assertion/exception excerpt;
   - classification: **caused by this PR** / **pre-existing on base** / **unknown**;
   - path to full log.
4. Merge only after PO accepts residuals or failures are fixed. Focused KEEP packs (PrefixCoverage, ACC oracles) do **not** replace this gate.

**Durable lesson:** a full-suite run can show pre-existing/stale failures (stale factories, badge oracles vs a newer label) while focused ACC packs and regression are green. Without the full-suite signal, merge risk is hidden.

**Durable lesson:** an admin dashboard showed an error state on Postgres while sqlite Feature tests were green and `assertSuccessful` did not catch `uiState=error`. See **SQL Feature tests and UI error copy**.

---

## SQL Feature tests and UI error copy

Laravel directory is `src/tests/Feature/`; the **process layer name** is **`integration`**. `feature` is a **deprecated alias** — see `docs/process/traceability.md` §4.

Default PHPUnit in this repo uses sqlite (`src/phpunit.xml`). Production and Compose app DB are **pgsql**.

| Rule | Why |
| --- | --- |
| Feature tests (`src/tests/Feature/`, process layer **`integration`**) that hit SQL must **run** (or be proven equivalent) on **pgsql** matching production | sqlite green is not production-DB proof |
| Livewire / UI tests in that layer must `assertDontSee` catch-all error copy (e.g. «Не удалось загрузить…»), not only HTTP 200 / `assertSuccessful` | HTTP 200 + Livewire `uiState=error` still ships a broken screen |

`qa-auditor` → `blocked` / `rejected` when SQL-touching Feature coverage for the increment was only sqlite with no pgsql proof, or when UI tests assert status only and the catch-all error banner is in the response.

---

## `state.yaml`

```yaml
version: 2
epic: "<epic>"
lane: "fast|standard|critical|bootstrap"
status: "executing|planned|awaiting_approval|done|blocked|failed|verification|draft|archived"
current_stage: "architecture-generator"
owner: "pipeline-orchestrator"
updated_at: "<ISO-8601>"
approvals:
  requirements: "pending|approved|skipped|draft"
  architecture: "pending|approved|skipped|draft"
  design: "pending|approved|skipped|draft"
  contracts: "pending|approved|skipped|draft"
  qa_plan: "pending|approved|skipped"
blocking_reason: null
# scope_overrides (optional):
#   infrastructure: required | backend: skipped | frontend: skipped | …
#   browser_smoke: required | skipped
#     — Playwright SM DoD. Default required on standard/critical when any
#       user-visible UI (Filament OR Vue) is in the wave.
#     — frontend: skipped = Vue triad N/A ONLY; does NOT waive browser_smoke.
#     — skip SM only with browser_smoke: skipped + PO ok + matrix waiver.
scope_overrides: {}
```

Registry: `docs/epic/INDEX.md`, `docs/epic/README.md`.

---

## `events.log`

Append-only: `stage_enter`, `stage_done`, `handoff_validated`, `handoff_rejected`, `approval_wait`, `approval_granted`, `lane_escalated`.

```text
2026-04-14T10:40:03Z | stage_done | architecture-auditor | verdict=approved
```

---

## Architecture artifact

`docs/epic/<epic>/plans/architecture-generator/architecture.md` — sections: problem frame, solution options, services/components, library table, 1/5/15 RPS, non-goals.

---

## Execution policy

1. Orchestrator enforces auditor gate per `config.yaml`.
2. Laravel / Vue / browser scope: `docker-compose-runtime-preflight` — no `approved` without stack evidence.
3. Backend / frontend: `git-branch-handoff-preflight` before auditor.
4. **Infrastructure scope** (orchestrator): required when PR/epic touches `docker-compose*.yml`, `docker/nginx/`, `docker/php/Dockerfile`, `.github/workflows/`, `scripts/server/`, `scripts/deploy/`, `scripts/ci/`, or platform specs/manuals that change behavior. Pure app epics: `infrastructure` → `skipped` in `events.log`. CI-only platform epics: `infrastructure` required; backend/frontend skipped.
5. **Infrastructure → runtime:** orchestrator must not open `runtime-generator` until `infrastructure-auditor` → `approved` when infrastructure was in epic scope. Lane `bootstrap`: enforced as `hard_gate` in `config.yaml` (other lanes: orchestrator pilot rule until escalated).
6. **Design → contracts/frontend:** `hard_gates` require `design-auditor` → `approved` before `contracts` or `frontend` when design is in scope. Waived when lane or `scope_overrides.design` is `skipped` (`unless_stage_skipped: design`).
7. **Fast lane UI:** on `lane: fast`, if epic touches `src/resources/js/**` or P0 UI FR rows, orchestrator sets `scope_overrides.design: required` and does **not** skip design (design is `optional` in matrix but mandatory for UI epics).
8. **GAP-UI / MS-* vs Playwright DoD:** UI merges still need screenshot evidence in QA artifact or PR (`ui-states`) and green `ui-probes`. **«Full Playwright optional until CI promotion»** refers to **GitHub Actions only** — do **not** skip Filament/admin (or other) browser smoke from increment DoD when `browser_smoke` is required (default on `standard`/`critical` with user-visible UI). `frontend: skipped` does **not** waive that. GAP-UI screenshots do **not** replace Playwright. Specs stay on a docs-only PR; CI still must **not** require Playwright E2E.
9. **Visual QA:** after `frontend-auditor` → `approved` on UI epics, orchestrator dispatches `visual-qa-reviewer` (order: `ui-probes` → screenshot baseline → vision per UI-ID; a red probe forces `reject`) (`config.yaml` → `orchestrator_optional_roles`). **Required** on lanes `standard` and `critical` (`hard_gates` artifact `visual-verdict`; CI). **Optional** on `fast` if GAP-UI screenshot evidence exists. `qa-auditor` → `blocked` on visual P0 rows when `visual-verdict.md` is missing on required lanes **for runs on or after `artifact_gates.effective_at`**. HTTP or Playwright evidence. Waiver: `artifact_gate_waived | visual-verdict`. On the same verdict file, fill the live judgment rows (UX-CR-01/03/04/06, dialogs, empty submit); any applicable `0` → overall `reject`. **Filament** waves also run ADM-LIFE / ADM-TYPE / ADM-CHROME / **ADM-CMS-LIST** from `docs/process/admin-panel-screens.md` (card redirects, fonts, chrome, Content-group sibling lists) even when `frontend: skipped`. Illustration waves must not treat geometry-only checks as pass. **Mock pack generation:** live element (icon, illustration, how-scene) version must match the mock file generation; leftover previous generation in the same slot is a reject; chrome fix is toward the mock (`visual-qa-gate` step 3). Score below-fold from full mock, not fold.
10. **Admin Filament screens:** `docs/process/admin-panel-screens.md`. New SoftDeletes cards need redirect URL tests; lists need 1:1 sort vs stacks; destructive actions need password + role tests. Visual-qa hunts **fonts** (ADM-TYPE) separately from glyph parallel (`ui-probes` / admin helper). View/edit cards share header actions (ADM-CARD) unless PO waives. Content-group lists need ADM-CMS-LIST sibling hunt.
11. **Security on admin/auth waves:** `architecture-auditor` fills SEC-* (`application-security-gate`). PO may add on-demand Cursor `security-review`. Not a substitute for backend-auditor authz tests.
12. **Acceptance:** `acceptance-planner` runs as soon as `requirements-auditor` is approved (early planner, `planner_after: requirements`), freezing the checklist from every requirement ID. After runtime, `acceptance-generator` collects evidence per row and `acceptance-auditor` approves only with zero P0 `not_verified`/`not_implemented`. `hard_gates`: release never starts without `acceptance-auditor` approved (skip only via `scope_overrides.acceptance: skipped` + reason; required on `standard`/`critical`). Acceptance never edits code (`docs/process/acceptance.md`).
13. **Skill factory (optional):** `skill-factory` is user-invoked only. Never a dispatch wave. Never writes `src/`.
14. **QA primary run:** PHPUnit and approved Playwright smoke execute in the **Cursor environment** on the PR branch (`pipeline.md` § QA execution). Shared VPS/staging compose is extra, never a substitute. Missing **QA run evidence** → `qa-auditor` `blocked`. Do not add Playwright E2E to GitHub Actions. SQL-touching **integration** tests (`src/tests/Feature/`): pgsql proof; Livewire/UI: `assertDontSee` catch-all error copy (`pipeline.md` § SQL Feature tests).
15. **PO eye:** user-visible admin/public UI — PO visual on the impl PR branch before merge. Orchestrator does not merge while PO eye or its blockers remain.
16. **GitHub control plane:** chunk the `orchestrator` issue queue; daily report on orchestrator-labeled **feature PRs** only; In Progress = issue comment; no issue close without PO yes.

---

## Cursor: quick start

```text
Запускаем pipeline для эпика <epic>.
Роль: pipeline-orchestrator.
Лейн: standard (если не укажу иное).
Создай/обнови docs/epic/<epic>/pipeline/state.yaml и events.log.
Добавь строку в docs/epic/INDEX.md, если эпик новый.
Веди по docs/process/pipeline.md и config.yaml; стоп на approval-gates.
```

Default: orchestrator drives all stages **and** the GitHub `orchestrator` queue (chunked). Manual stage = override only. Do not dump every labeled issue in one wave. Daily report = orchestrator-labeled **feature PRs** only.

### Lane selection

- `fast` — small, low-risk; `design` and `runtime` **optional** in matrix — but **UI epics must run design** (orchestrator sets `scope_overrides.design: required` when `src/resources/js/**` or P0 UI FR rows); `hard_gates` unchanged
- `standard` — default (`config.yaml`)
- `critical` — auth, security, payments, core infra (same required stages as `standard`; stricter human review expected)
- `bootstrap` — greenfield platform bootstrap (compose, CI, deploy skeleton); slug prefix `platform-bootstrap` or `lane_escalated` in `events.log`; `design` skipped; `infrastructure` required; qa via `qa-bootstrap-gate` skill (BQA-*), not full TestOps/PHPUnit stack

### Control commands

```text
Для эпика <epic> эскалируй lane с <current> до critical. Обнови state и events.log.
```

```text
Для эпика <epic> остановись на ближайшем approval gate без моего подтверждения.
```

```text
Покажи snapshot pipeline для <epic>: lane, current_stage, status, blocking_reason, next_stage.
```

```text
Для эпика <epic> выполни только stage <stage-name>. Обнови state.yaml и events.log. Не переходи дальше автоматически.
```

### Healthy run

1. `state.yaml` matches reality.
2. `events.log` append-only.
3. Handoffs complete with evidence.
4. Lane gates from `config.yaml` respected.
5. `REPORT.md` exists at closure.
6. `release-auditor` → `verdict=approved`.
7. User-visible admin/public UI: **PO eye** passed or n/a. Playwright `SM-*` in `qa_plan` has Cursor-env evidence (CI still without E2E).

---

## PR to `dev`

Checklist: `docs/templates/release-planner/plan-pr-dev-closure.md`.  
CI: `.github/workflows/ci.yml` (PHPUnit, Vite, `validate-pipeline-auditors.py`).  
Auditor matrix: `scripts/ci/parse-auditor-matrix.py` on `events.log`.

**Human reviewer gates (unchanged):** PRs target **`dev`**.

| Role | Reviews |
| --- | --- |
| **Reviewer** | Always on code (product, tests, and spec files in the PR) |
| **Arch** | ADR / schema / process |
| **SA** | ТЗ / traceability |
| **QA** | User-visible / batch & import jobs |
| **Infra** | CI / deploy |
| **UX** | Public site / admin / design system |

Orchestrator does not merge while **PO eye** or open blockers from that review remain. Do not close linked GitHub issues without explicit PO yes.

**CI scope (epic in PR diff):** requires `pipeline/state.yaml`; `events.log` mandatory when `status` ∉ `{planned, draft, archived}`; validates lane required stages, `hard_gates` order (except `status: blocked` retro), **artifact gates** (`visual-verdict.md`, canonical `screen-recipe.md`, coder-draft absorb) with grandfather `artifact_gates.effective_at`, canonical `audit-notes.md` per auditor verdict. Informal statuses (`awaiting_po_eye`, `in_progress`, `idle`, …) alias to canonical tokens in `validate-pipeline-auditors.py`. `scope_overrides.browser_smoke` is a Playwright DoD flag, **not** an auditor stage. Informal auditor verdicts (`approved_out_of_scope`, `approved_for_po_review`) alias to `approved`. Paths under `docs/epic/shared/` are excluded from epic scope. Process-only PRs still check `orchestrator_optional_roles.required_lanes` ↔ `hard_gates` artifact path parity.

**CI scope (always):** `project-profile-lint` validates `./project-profile.yaml`; `validate-process-kit` verifies Layer 1 paths from [`process-kit-manifest.md`](./process-kit-manifest.md).

