# Glossary

Ubiquitous language for **feature delivery** (`docs/process/`).  
Do not confuse with **product** bounded contexts in code (`Order`, `Catalog`, …) — see `docs/arch/ARCHITECTURE_VISION.md`.

---

## Delivery context (this repo)

| Term | Meaning |
| --- | --- |
| **Epic** | Aggregate root of one feature run. Owns `docs/epic/<epic>/` — state, events, requirements, plans, report. External references enter only via handoff. |
| **Stage** | One phase of the pipeline (`intake` … `release`). Same IDs as `domain` in `config.yaml` and agent names (`<domain>-auditor`). |
| **Pod** | Triad on one stage: `planner` → `generator` → `auditor`. |
| **Dispatch wave** | One orchestrator step: a triad role for one domain, or the same role for parallel domains at the same `order` (`parallel_with`). |
| **Lane** | Risk profile: `fast` \| `standard` \| `critical` \| `bootstrap`. Controls which stages are `required` / `optional` / `scope` / `skipped` — see `config.yaml` → `lanes`. Does **not** relax auditor verdicts. |
| **Hard gate** | Cross-lane invariant from `config.yaml` → `hard_gates`. Global gates apply to every lane; gates with `lane:` apply only to that lane (e.g. bootstrap: infrastructure after architecture, runtime after infrastructure). `before` is a **domain id** (`architecture`, not `architecture-planner`). Gates with `unless_stage_skipped: design` waive when lane or `scope_overrides` marks `design: skipped`. Gates with `artifact:` are **CI file checks** (not domain order): `visual-verdict`, `screen-recipe`. |
| **Artifact gate** | `hard_gates` entry with `artifact:` + `path`. Enforced by `scripts/ci/validate-pipeline-auditors.py`. Grandfather: `artifact_gates.effective_at`. Waiver: `events.log` `artifact_gate_waived \| <id>`. |
| **Gate** | Auditor invariant: next domain opens only after `verdict=approved` (or orchestrator `blocked` with reason). |
| **Handoff** | Structured packet between roles (`input_complete`, `output_complete`, `evidence_links`, `verdict`). |
| **Contract artifact** | Published language between implementation stages — API/DB/Inertia docs under `plans/contracts-generator/`. Not a domain entity in code. |
| **Plan path** | `docs/epic/<epic>/plans/<domain>-<role>/` — same IDs as agents (e.g. `backend-generator`, `contracts-generator`). |
| **QA plan path** | Canonical live QA plans: `docs/epic/<epic>/plans/qa-planner/` (templates `docs/templates/qa-planner/`). **Deprecated:** `docs/feature/<name>/plans/qa-planner/` — old tree; do not create; not SSOT. |
| **Cursor environment** | Cloud Agents / Cursor env for this repository. Checkout is the **PR branch**. **Primary** place to run PHPUnit (`src/tests`) and approved Playwright smoke from the epic QA plan. Shared VPS / staging compose is optional extra, never a substitute. Also where **PO eye** may run. |
| **Frontend domain** | Vue/Inertia triad only (`src/resources/js/**`, frontend-* agents). `scope_overrides.frontend: skipped` means **Vue triad N/A** — **not** «no browser smoke». |
| **Filament admin UI** | Staff Filament pages/resources (`app/Filament/**`). Delivered by **backend** (+ design light). User-visible admin UI still triggers Playwright `browser_smoke` DoD on `standard`/`critical` when in the wave. |
| **`browser_smoke`** | Scope-override key for Playwright `SM-*` / `tests/smoke/<epic>/`. Default **`required`** on lanes `standard`/`critical` when **any** user-visible UI (Filament **or** Vue) is in scope. Skip only via `browser_smoke: skipped` + explicit PO ok + matrix waiver. |
| **QA run evidence** | Pack required in the epic QA report **and** a PR comment or PR body section: environment name, git SHA, commands run, pass/fail counts or log excerpt. Informal «прогнали на стенде» is **not** evidence. Missing pack → `qa-auditor` `blocked` / `rejected`. |
| **Orchestrator queue** | GitHub issues labeled `orchestrator`. The control plane **chunks** this queue (one cone / related set per wave). Not a second pipeline. |
| **PO eye** | PO visual check on the **impl PR branch** (local Compose or Cursor environment) for user-visible admin/public UI. Delivery gate. Merge blocked while pending or while blockers from that review remain. |
| **In Progress (GitHub)** | A **comment on the issue**. GitHub Issues have no Status field — do not invent a board column. |
| **TestOps docs PR** | Docs-only PR from `dev`: smoke/e2e specs and SM matrix rows. Separate from the impl PR. `qa-generator` (Playwright code) waits on PO `qa_plan`. |
| **Verdict** | Auditor outcome: `approved` \| `rejected` \| `blocked`. Informal PASS/FAIL/GAP prose is **not** a verdict — map PASS → `approved`, FAIL → `rejected`. |
| **Traceability** | Per-epic package under `docs/epic/<epic>/traceability/` — see `traceability.md`. |
| **UC** | Use case `UC-<EPIC>-<NNN>`; meta `screen:*`; types `UI-SCREEN` \| `HTTP-API` \| `BATCH-JOB`. |
| **AC-*** | Acceptance criterion `AC-<n>` (no zero-pad) **scoped inside** a `UC-<EPIC>-<NNN>` block (e.g. `UC-CAT-003` → `AC-1`). Not a global `AC-001`. |
| **BR** | Business rule `BR-<EPIC>-FR-<x.y>-<nn>` — oracles; not security/performance. |
| **NFR-*** | Non-functional track (`NFR-TR-5`, …) — separate from BR. |
| **GAP-*** | Spec/coverage gap `GAP-<EPIC>-<nnn>` only (e.g. `GAP-CAT-003`). Informal `GAP-Q-*` is **non-normative** — do not create. |
| **SM-*** | Smoke test id (Playwright `tests/smoke/<epic>/`). Prefer epic-coded `SM-<EPIC>-<nn>` (`SM-CF-01`, `SM-SLK-01`); short `SM-<nn>` is valid. Tags `@epic @tier @layer:smoke`. |
| **SMK-*** | **Deprecated alias** for smoke test ids. Keep existing SMK matrix/spec rows; **do not mint new** SMK ids. Distinct from seeder article `SMK-TEST-001` (fixture SKU, not a test id). |
| **REG-*** | E2E regression test id (`tests/e2e/<epic>/`) — only with an approved regression spec. Not a dump for missing Unit/Feature. |
| **IT-*** | PHPUnit Feature/integration matrix `tests[].id`. Path `src/tests/Feature/`. Layer `integration` (alias `feature`). New rows must use `IT-*`. |
| **FT-*** | **Legacy alias** for the same PHPUnit Feature layer as `IT-*`. Keep historical rows (e.g. `FT-CF-09`); **do not mint new** FT ids. |
| **MS-*** | Manual step ids. **Forbidden as coverage** — never a matrix outcome. Coverage = automated test or `waiver`. |
| **TC-*** | Informal numbered cases (`TC-001`) with no defined kind. **Forbidden** — use `IT-*` / `SM-*` / `REG-*`, or omit id on Unit rows. |
| **Test layer `unit`** | PHPUnit `src/tests/Unit/`. BR oracles keep `@br:` tags. `tests[].id` may be omitted; do not invent `MS-*`. |
| **Test layer `integration`** | PHPUnit `src/tests/Feature/`. **Primary** matrix `tests[].layer` value for Feature tests. |
| **Test layer `feature`** | Documented **alias** of `integration` — same path `src/tests/Feature/`. Not a third layer. |
| **Test layer `smoke`** | Playwright `tests/smoke/<epic>/`. |
| **Test layer `e2e-regression`** | Playwright `tests/e2e/<epic>/` only with approved `REG-*` spec. |
| **semantic:** | Shared meaning tag across BR/UC/tests (`semantic:offer.hidden.public-excluded`). |
| **delta:** | Change tag: `none` \| `clarify` \| `scope` \| `approved` \| `waiver` \| `blocker`. |
| **Test layer `unit`** | PHPUnit `src/tests/Unit/`. `@layer:unit`. BR oracles keep `@br:`. |
| **Test layer `integration`** | Canonical process layer for PHPUnit HTTP/API/jobs/exports. On-disk path stays `src/tests/Feature/` (Laravel directory — do not rename). Matrix `tests[].layer` = `integration`. When a PHPUnit test carries `@layer:`, the value is `integration`. Test IDs `IT-*`. |
| **Test layer `feature`** | **Deprecated alias** of `integration` — same path `src/tests/Feature/`. Not a third layer. Keep existing matrix `layer: feature` until a migration PR; new rows and tags must use `integration`. |
| **Test layer `smoke`** | Playwright `tests/smoke/<epic>/`. `@layer:smoke`. |
| **Test layer `e2e-regression`** | Playwright `tests/e2e/<epic>/` only with an approved `REG-*` spec. `@layer:e2e-regression`. |
| **Tier** | Test priority `P0` \| `P1` \| `P2` — P0 gate = green + no uncovered P0. |
| **Design concept** | Global visual/UX SSOT for the design triad: `docs/epic/shared/ux-ui/design-concept.md`. Surface wireframes / DC-* catalog: `docs/platform/design-system/concept/design-concept.md` (+ handbook). **Not** per-epic copies. |
| **Epic design spec** | Feature behavior/regions: `docs/epic/<epic>/plans/design-generator/design-spec-no-figma.md` — derived from shared concept + platform catalog. |
| **Screen recipe** | Kit compilation per region. **Canonical:** `plans/design-generator/screen-recipe.md` (`RECIPE-ID` + `KIT-ID` + `Ui*`). Catalog: `docs/platform/design-system/recipes/`. Each P0 row carries a **UI-ID** rendered as `data-ui`. |
| **Citation budget** | For new UI evidence: recipe + kit id + **one** handbook §3 concept §. Not a token-table copy. |
| **UI probes (UIP)** | Deterministic UI checks (`.cursor/skills/ui-probes`): static lint TOK/HDG (`scripts/ci/ui-static-lint.py`) + Playwright DOM probes + axe. frontend-auditor rows UIP-01…04. Replaces the former V-LIVE judgment rows. |
| **Acceptance checklist** | Frozen list of acceptance rows (`ACC-*`) built from every requirement ID right after requirements-auditor; statuses `implemented\|partial\|not_implemented\|not_verified\|disputed` (`docs/process/acceptance.md`). |
| **Data spec** | Per-epic `traceability/data-spec.yaml`: requirement → concept → owner column/contract field → copies → tests; merged into `docs/arch/data-dictionary.yaml` (`docs/process/data-spec.md`). |
| **UX-H** | Task-usability scores UX-H-01…10 (Nielsen, compressed) on P0 surfaces. Skill `ux-heuristic-audit`. Scale `0\|1\|2\|n/a`. Any applicable `0` or sum < 70% of `2 × count` → reject. Not a CI artifact. |
| **UX-CR** | Crooked-chrome hunt UX-CR-01…06 on the recipe (former 07 header∥cell and 08 icon+label CTA are measured by `ui-probes`): mixed button hierarchy, same look ≠ same behavior, sibling pattern drift (Vue `RECIPE-DATA-PANEL` density vs the etalon table: cart/orders/lists; admin CMS-content lists vs `ADM-CMS-LIST`), CTA slot jump, stacked header∥cell (line count + **first-glyph** left edge; the designated etalon list is the admin glyph reference; tables must show in full or scroll — no chewed columns, 1 word / 1 header line, max 3 levels). Same skill and thresholds as UX-H. Header∥cell, sibling Vue density, and sibling admin CMS list fails are visual-QA **before PO eye**. |
| **Visual verdict** | Per-epic post-impl QA: `docs/epic/<epic>/plans/qa-planner/visual-verdict.md`. Required on `standard`/`critical` UI for auditor runs on or after `artifact_gates.effective_at`. Playwright or HTTP screenshots. Includes UX-H + UX-CR tables on new runs (prompt, not CI). |

---

## Roles

| Role | DDD-style view | Responsibility |
| --- | --- | --- |
| **Orchestrator** | Process manager (control plane) | Feature delivery: GitHub `orchestrator` queue, daily feature-PR report, **PO eye**, QA triad dispatch, `current_stage` / `events.log`. Not a second pipeline. |
| **Planner** | Specification | Bounded plan; no generator deliverables. |
| **Generator** | Implementation | Artifacts/code within plan; evidence, no self-approve. |
| **Auditor** | Policy enforcement | Verifies invariants; fail-closed; does not mutate upstream artifacts. |
| **Optional role** | On-demand specialist | Not in `domains[]`: `skill-factory`, `visual-qa-reviewer`, `security-review`. |

---

## Invariants (epic aggregate)

1. `events.log` is append-only.
2. `state.yaml` reflects the latest committed stage — only orchestrator moves `current_stage`. Orchestrator also owns the GitHub `orchestrator` queue and **PO eye** merge gate (`pipeline.md`).
3. Required stage for active lane cannot be skipped without lane change recorded in `events.log`. Lane matrix value `skipped` means the stage is never dispatched (bootstrap: `design`).
4. `contracts` stage requires `architecture-auditor` → `approved` (`config.yaml` → `hard_gates`). Any `architecture` role requires `requirements-auditor` → `approved` first.
5. `contracts` and `frontend` stages require `design-auditor` → `approved` when design is in scope (`lanes.*.design` ≠ `skipped` and `scope_overrides.design` ≠ `skipped`).
6. Epic `done` requires `release-auditor` → `approved` and `REPORT.md`. On `standard`/`critical` with frontend in play, also `visual-verdict.md` when `qa-auditor` ran on or after `artifact_gates.effective_at` (unless waived).

---

## Product context (code) — separate boundary

| Term | Where |
| --- | --- |
| **Bounded context** | Laravel modules / product areas (`orders`, `import`, `auth`, …) |
| **Domain model** | Eloquent entities, services in `src/` |
| **ADR / vision** | `docs/arch/` |

**Rule:** pipeline **stage** `contracts` produces integration contracts; product **bounded context** implements them in `backend` / `frontend` stages.

---

## Anti-patterns

| Avoid | Use instead |
| --- | --- |
| «Domain» when meaning product area in process docs | **Stage** or **bounded context** (explicit which) |
| Auditor fixes requirements or picks PO defaults | `blocked` + remediation to generator/planner |
| Epic state in chat only | `state.yaml` + `events.log` |
| Parallel doc trees (`second-cycle/`) | Revision block in existing plan file |
| QA plans under `docs/feature/<name>/plans/qa-planner/` | `docs/epic/<epic>/plans/qa-planner/` only (old `docs/feature/` tree is deprecated) |
| Skip automated tests because compose is already up on the stand/VPS | Run in **Cursor environment** on the PR branch; attach **QA run evidence** |
| Informal «прогнали на стенде» as sign-off | Environment name + SHA + commands + pass/fail (report + PR) |
| Dump the whole GitHub `orchestrator` queue in one agent wave | Chunk: one cone / related set; comment In Progress on the issue |
| Close GitHub issues because the PR is green | Explicit PO yes |
| Treat `frontend: skipped` as Playwright / SM off-ramp | `frontend: skipped` = Vue triad N/A only. Skip SM via `browser_smoke: skipped` + explicit PO ok + matrix waiver |
| Treat Filament-only / historical SM-not-blocking waiver as DoD off-ramp | Explicit PO ok; otherwise Playwright SM stays in increment DoD when user-visible UI is in the wave / `qa_plan` includes those rows |
| sqlite Feature green as production-DB proof | Run or prove SQL-touching **integration** tests (`src/tests/Feature/`) on **pgsql**; Livewire/UI: `assertDontSee` catch-all error copy |
| Treat Laravel `Feature/` and process `feature` as a second layer equal to `integration` | Process layer is **`integration`**; `feature` is a **deprecated alias**; path stays `src/tests/Feature/` |
| Stuff TestOps SM specs into the impl PR | Separate **TestOps docs PR** from `dev`; generator after approved spec |
| GAP-UI screenshots instead of approved Playwright for Filament/admin P0 | Screenshots complement; they do not replace `SM-*` once those rows are in `qa_plan` |
| New `SMK-*` or `FT-*` as preferred test ids | `SM-*` / `IT-*`; keep existing SMK/FT rows until a migration PR |
| Informal `TC-001` / `MS-*` / `GAP-Q-*` as coverage | `IT-*` / `SM-*` / `REG-*` / `GAP-<EPIC>-<nnn>`, or matrix `waiver` |
| `AC-001` as a global or zero-padded id | `AC-<n>` inside `UC-<EPIC>-<NNN>` |
| PASS / FAIL as auditor verdict | `approved` \| `rejected` \| `blocked` |

## Terms from the upstream framework (optional modules)

| Term | Meaning |
| --- | --- |
| **Recognition** | Intake verdict `existing_epic` \| `new_epic` \| `not_pipeline_work` (`epic-recognition`); `new_epic` needs owner approval |
| **Epic registry / charter** | `docs/epic/INDEX.md` / `docs/epic/<epic>/EPIC.md` — see `epic-model.md` |
| **Increment** | (Optional layout) one pipeline run inside a long-lived epic |
| **CONTEXT.md** | Discovery pack (sources, external systems, constraints, assumptions, out of scope, environments, open decisions) — complete before architecture (`requirements-discovery-pack`) |
| **Frozen release candidate** | Immutable revision + evidence manifest reviewed by the final audit |
| **Final audit** | Delta/risk review of one frozen candidate by all active auditors (`final-audit-and-process-feedback.md`) |
| **Process report** | Mechanical, judgment-preserving aggregation of final-audit reviews |
| **Process observation** | Workflow-quality finding; cannot change skills directly — needs an owner disposition |
| **Risk disposition** | Separate append-only record accepting/rejecting/deferring an immutable risk |
| **Core policy vs project skill** | Abstract policy (what conformity means) vs stack skill (how Laravel/Vue runs it); policy wins on conflict |

