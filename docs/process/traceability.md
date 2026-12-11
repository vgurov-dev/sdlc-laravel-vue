# Traceability — requirements-backed testing

**Status:** draft (process PR)  
**Version:** 1.9  

**Applies from:** merge to the integration branch — before epic SA (e.g. `demo-feature`)

Normative process for **per-epic** traceability: ТЗ → FR catalog → UC / BR / AC → tests → TestOps report (optional; ReportPortal in the reference setup).

Glossary: `docs/process/glossary.md`. Test tiers: `docs/testops/TESTING_STRATEGY.md` §5.

---

## 1. Source hierarchy

| Layer | Artifact | Role |
| --- | --- | --- |
| 1 | `docs/artefacts/<normative-spec>.pdf` | **Normative product truth** |
| 2 | `docs/epic/<epic>/traceability/normative-fr-catalog.md` | Snapshot of FR in scope |
| 3 | `docs/epic/<epic>/traceability/use-cases.md` | Behavior (`UC-*`) |
| 4 | `docs/epic/<epic>/traceability/business-rules.md` | Data/oracle rules (`BR-*`) — not security/performance |
| 5 | `docs/epic/<epic>/traceability/nfr-matrix.md` | `NFR-*` (latency, CAPTCHA, etc.) |
| 6 | `docs/epic/<epic>/traceability/traceability-matrix.yaml` | FR ↔ UC ↔ BR ↔ AC ↔ tests |
| 7 | `docs/epic/<epic>/traceability/waiver-registry.md` | Intentional P0 gaps |
| 8 | `src/**`, `tests/**` | **Consequence** of approved docs |

On conflict: **update UC/BR/AC and matrix**, not ТЗ. Record in `traceability/CHANGELOG.md` and matrix `delta` fields.

**Superseded docs:** move to `docs/epic/archive/<epic>/<YYYY-MM-DD>/` — see `docs/epic/archive/README.md`. Do not keep parallel «old» and «new» trees in the active epic folder.

---

## 2. Identifier formats

| Kind | Pattern | Example |
| --- | --- | --- |
| Epic slug | kebab-case | `demo-feature` |
| UC | `UC-<EPIC>-<NNN>` | `UC-CAT-003` |
| UC meta | `screen:<sub-screen>` | `screen:filters` |
| UC type | `UI-SCREEN` \| `HTTP-API` \| `BATCH-JOB` | |
| BR | `BR-<EPIC>-FR-<x.y>-<nn>` | `BR-CAT-FR-4.8-01` |
| Semantic tag | `semantic:<slug>` | `semantic:offer.hidden.public-excluded` |
| NFR | `NFR-<code>` | `NFR-TR-5` |
| Open question | `Q-<nnn>` | `Q-012` |
| Gap | `GAP-<EPIC>-<nnn>` only | `GAP-CAT-003` |
| AC | `AC-<n>` inside a UC block (no zero-pad) | `UC-CAT-003` → `AC-1` |
| Smoke (primary) | `SM-*` — prefer epic-coded `SM-<EPIC>-<nn>`; short `SM-<nn>` is valid | `SM-CF-01`, `SM-SLK-01`, `SM-01` |
| Smoke (deprecated alias) | `SMK-*` | existing rows only — **do not mint new** |
| PHPUnit Feature / integration (primary) | `IT-*` — prefer `IT-<EPIC>-<nn>` | `IT-CAT-01` |
| PHPUnit Feature (legacy alias) | `FT-*` | historical matrix rows — same layer as `IT-*`; **do not mint new** |
| Regression | `REG-*` | `REG-CS-03` |

**Aliases (keep working, do not prefer for new work):** `SMK-*` = smoke; `FT-*` = PHPUnit Feature/`IT-*`. Mass-rename of living matrices is a follow-up PR.

**Do not create / do not count as coverage:** informal `GAP-Q-*`; `MS-*` (manual); `TC-001` (undefined kind); `AC-001` as a global or zero-padded id. Auditor verdicts are `approved` \| `rejected` \| `blocked` — not PASS/FAIL prose.

**Seeder SKU vs smoke id:** `SMK-TEST-001` is a fixture article code (`SmokeTestopsSeeder`), **not** a smoke test id.

**Sub-screens:** one UC per sub-screen (filters, sort, grouping, empty…) — not one mega-UC per route.

---

## 3. Business rules vs UC vs NFR

| Track | Covers | Test layer |
| --- | --- | --- |
| **UC** | Flows, screens, API endpoints | `integration` (HTTP/API/Inertia in `src/tests/Feature/`), smoke browser |
| **BR** | Invariants, oracles on objects | `unit`, API `integration` |
| **NFR** | Performance, security, HTTPS | Benchmarks, security `integration` tests, or `waiver` in matrix |

BR documents **object(s)** or **relation**. Same meaning across BRs → shared `semantic:*` on tests.

---

## 4. Test layers and tags (PHPUnit + Playwright + ReportPortal)

### Layers (matrix `tests[].layer`)

| Layer | Tool | Path | CI | ReportPortal |
| --- | --- | --- | --- | --- |
| `unit` | PHPUnit | `src/tests/Unit/` | yes | no |
| `integration` | PHPUnit | `src/tests/Feature/` | yes | no |
| `nfr` | PHPUnit / benchmarks | per `nfr-matrix.md` | varies | no |
| `smoke` | Playwright | `tests/smoke/<epic>/` | **no** | yes (TestOps) |
| `e2e-regression` | Playwright | `tests/e2e/<epic>/` | **no** | yes (TestOps, when wired) |
| `bootstrap` | BQA commands | profile + compose | per gate | no |

**Deprecated alias:** `feature` = `integration` (same on-disk path `src/tests/Feature/`). Not a third layer. Living matrices may still say `layer: feature`; new rows and `@layer:` tags must use `integration`. Mass-rename of matrix `layer: feature` → `integration` (and `FT-*` → `IT-*`, `SMK-*` → `SM-*`) is a follow-up PR.

**Primary execution** (PHPUnit + approved Playwright smoke): **Cursor environment** on the PR branch — `docs/process/pipeline.md` § QA execution, glossary **Cursor environment** / **QA run evidence**. CI green is not a substitute for that pack. Do **not** require Playwright E2E in GitHub Actions. **CI-optional ≠ DoD-optional:** once `qa_plan` includes `SM-*` (including Filament admin), those rows are increment DoD. GAP-UI screenshots do not replace them.

**Policy:** no **manual** / `MS-*` as coverage outcome — only automated paths or `waiver` in matrix. Informal `TC-001` is not a coverage id. Exploratory Playwright MCP is **not** a matrix row. Shared VPS / staging compose is optional extra, never a substitute for the Cursor-env run. **`browser_smoke`** (Playwright SM DoD) defaults to **required** on `standard`/`critical` when any user-visible UI (Filament or Vue) is in scope. `frontend: skipped` = Vue triad N/A only — **never** an SM off-ramp. Skip SM only via `browser_smoke: skipped` + **explicit PO ok** + matrix waiver.

**Unit rows:** PHPUnit `src/tests/Unit/` — BR oracles keep `@br:` tags. `tests[].id` may be omitted (or a descriptive key already in the matrix). Use `IT-*` only when a Feature sibling exists. Do not invent `MS-*`.

### Tags (mandatory on automation)

| Tag | Required | Values |
| --- | --- | --- |
| `epic:` | yes | epic slug |
| `tier:` | yes | `P0` \| `P1` \| `P2` |
| `layer:` | Playwright required; PHPUnit when tagged | Playwright: `smoke` \| `e2e-regression` (in `test.describe` title). PHPUnit Feature-directory tests: **`integration` only** (`feature` is a deprecated alias). Unit: `unit`. |
| `uc:` | when UC flow | `UC-CAT-003` |
| `br:` | when oracle | `BR-CAT-FR-4.8-01` |
| `semantic:` | when shared meaning | `semantic:…` |
| `delta:` | yes | see §5 |
| `ref:` | if `delta` ∉ {`none`, `waiver`} | `Q-012`, `GAP-CAT-003` |

**Playwright example:** `test.describe('demo-feature @epic:demo-feature @layer:smoke @tier:P0', …)`  
**Test IDs (matrix `tests[].id`):** smoke primary `SM-*` (prefer `SM-<EPIC>-<nn>`; `SMK-*` is a **deprecated alias** — keep existing rows, do not mint new); regression `REG-*`; PHPUnit Feature/integration primary `IT-*` (`FT-*` is a **legacy alias** for the same layer / `src/tests/Feature/` — keep existing rows, new rows must use `IT-*`). Matrix `tests[].layer` primary for that PHPUnit path is `integration`; `feature` is the documented alias (not a third layer). See §2 and `docs/process/glossary.md`.

**ReportPortal export (minimum):** `epic`, `tier`, `layer`, `uc`, `br`, `semantic`, `delta`, `ref`, `status`, `test_id`.

---

## 5. Delta lifecycle

| `delta:` | Meaning |
| --- | --- |
| `none` | Norm from ТЗ → catalog → UC |
| `clarify` | Text clarified; behavior unchanged |
| `scope` | Change agreed QA+architect; **awaiting PO** on change plan |
| `approved` | PO approved — replace `scope` in matrix/tests |
| `waiver` | Not implemented (+ `waiver-registry.md`) |
| `blocker` | Blocker closed (`ref:Q-*` / `ref:GAP-*`) |

`ref:` mandatory for `clarify`, `scope`, `approved`, `blocker`.

---

## 6. Coverage tiers (gate)

| Tier | Target | Gate |
| --- | --- | --- |
| **P0** | Smoke + CI `integration`, critical alternates | **Green + no uncovered P0** (test or waiver) |
| **P1** | `integration` / extended smoke | Tracked in matrix |
| **P2** | Backlog | Waiver OK |

**Trustworthy report:** pass rate + `validate-traceability.py` green on epic matrix.

---

## 7. Docs-first PR order (per epic)

1. **Process PR** (`traceability.md`) → merge `dev`.
2. **Docs PR** — `docs/epic/<epic>/traceability/*` + draft smoke spec (+ e2e-regression spec if matrix has `layer: e2e-regression`); **no** `src/**`.
3. PO sanity → QA + architect → merge docs to `dev`.
4. **QA triad** — `qa-planner` fills `docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md` (mirror of matrix); PO sets `approvals.qa_plan: approved` → then `qa-generator` (see `pipeline.md` § QA plan gate). **Never** write this mirror (or the QA plan) under `docs/feature/<name>/`. The triad reports to the **orchestrator**.
5. **Impl PR** — code + PHPUnit that belongs with that code; only after steps 3–4. **Do not** stuff TestOps SM specs into the impl PR (`pipeline.md` § Impl PR vs TestOps docs PR). **Primary test run** is the **Cursor environment** on the PR branch; attach **QA run evidence** (report + PR). Shared VPS/staging is extra, not a substitute. SQL-touching **integration** tests (`src/tests/Feature/`): pgsql proof. User-visible admin/public UI: **PO eye** before merge.
6. **TestOps docs PR** (when SM specs were not in step 2, or Filament/admin SM added later) — docs-only from `dev`. qa-generator Playwright **after** `qa_plan` on those rows.
7. Superseded `traceability/` (+ optional old `plans/`) → `docs/epic/archive/<epic>/<date>/`.

Developers: `docs/process/handoff-to-dev.md`.

---

## 8. Governance (epic docs PR)

| Step | Actor | Outcome |
| --- | --- | --- |
| 1 | SA (AI) | Draft traceability package |
| 2 | PO | Sanity («модульно не бред») |
| 3 | QA + architect | Questions; blockers without PO |
| 4 | PO | Approves change plan (`delta:scope` → `delta:approved`) |
| 5 | Merge | Docs to `dev` |

Final: QA + architect on PR; PO not required for merge if no pending `delta:scope`.

### PO sanity vs `qa_plan` (two steps, one PO)

| Gate | When | Artifact | `state.yaml` |
| --- | --- | --- | --- |
| **PO sanity** (this section, step 2) | Epic **docs PR** before merge to `dev` | `traceability/*`, draft smoke/regression specs | not set |
| **`qa_plan`** (`pipeline.md`) | Before **`qa-generator`** in QA triad | `test-requirements-traceability.md` synced with `traceability-matrix.yaml` | `approvals.qa_plan: approved` + `events.log` |

Same product owner may approve both in one review session, but **record them separately**: docs PR comment/Merge ≠ `qa_plan` until mirror file exists and `approval_granted | qa_plan` is logged. Lane **`bootstrap`:** `qa_plan` is required (never `skipped`).

Smoke-spec / e2e-regression-spec rows are **detail** for matrix `layer: smoke` / `e2e-regression` — PO signs the traceability package via `qa_plan`, not a parallel approval universe.

## 9. Epic traceability layout

```
docs/epic/<epic>/
  REQUIREMENTS.md              # index / рамка; ссылки на traceability/
  traceability/
    normative-fr-catalog.md
    use-cases.md
    business-rules.md
    nfr-matrix.md
    traceability-matrix.yaml
    waiver-registry.md
    CHANGELOG.md
  plans/
    qa-planner/                # CANONICAL QA plans — only here
      test-requirements-traceability.md   # PO mirror for approvals.qa_plan
      <feature-name>.md        # strategy / authz (template plan-qa-testing.md)
  pipeline/                    # как было
```

**Canonical QA plan path:** `docs/epic/<epic>/plans/qa-planner/` only.

**Deprecated (do not create, do not teach as canonical):** `docs/feature/<name>/` including `docs/feature/<name>/plans/qa-planner/`. That is the old tree being cleaned up. Do not treat the feature tree as the approved plan; retarget such work to the epic path.

**Primary test execution:** Cursor environment on the PR branch (`pipeline.md` § QA execution). Evidence pack is mandatory for `qa-auditor`.

Templates: `docs/templates/epic/traceability-package.md`, `docs/templates/qa-planner/test-requirements-traceability.md`.

---

## 10. Archive

When traceability or plans are superseded:

```
docs/epic/archive/<epic>/<YYYY-MM-DD>/
  traceability/          # снимок до переработки
  plans/                 # опционально
  README.md              # почему архивировано, ссылка на PR
```

Active epic folder contains **only current** traceability. See `docs/epic/archive/README.md`.

**Close-and-compact** (done / paused program): keep this `traceability/` in the live epic; move increment remainder and versioned `audit-notes-0.*` to `docs/epic/archive/<epic>/<YYYY-MM-DD>/`. Policy: `docs/process/pipeline.md` § Close-and-compact. Do not delete living `traceability/` because the epic is `done`.

---

## 11. Product matrix ↔ contracts

Two traceability layers — both required, linked by FR / UC IDs:

| Layer | Artifact | Owner stage |
| --- | --- | --- |
| **Product** | `traceability/traceability-matrix.yaml` | requirements → qa |
| **Contracts** | `plans/contracts-generator/*.md`, D-01… in contract README | contracts |

**Rule:** each contract file lists **FR / UC** it implements. QA P0 asserts product matrix; contract tests assert published API/DB/Inertia shapes. If contract omits a P0 UC row → `blocked` at contracts-auditor or waiver in product matrix.

Example: FR-4.8 in matrix → `inertia-search-props.md` + `SearchFilters` in contracts; BR `BR-CAT-FR-4.8-01` → PHPUnit oracle, not duplicated in contract prose.

---

## 12. CI validation

```bash
python3 scripts/ci/validate-traceability.py --matrix docs/epic/<epic>/traceability/traceability-matrix.yaml
python3 scripts/ci/validate-traceability.py --self-test
```

---

## Revision

| Version | Date | Summary |
| --- | --- | --- |
| 1.8 | 2026-09-02 | Canonical test IDs: smoke `SM-*` (SMK deprecated alias), PHPUnit Feature `IT-*` (FT legacy alias); gap `GAP-<EPIC>-<nnn>` only; AC `AC-<n>` in UC; forbid MS-/TC-001/GAP-Q as coverage |
| 1.9 | 2026-09-03 | Canonical PHPUnit process layer = `integration` (`@layer:integration`); `feature` deprecated alias; path stays `src/tests/Feature/` |
| 1.7 | 2026-09-02 | Playwright SM in increment DoD vs CI-optional; TestOps docs PR ≠ impl PR; waiver ≠ DoD off-ramp without PO ok |
| 1.6 | 2026-09-01 | Cursor environment = primary QA run; QA run evidence mandatory; VPS/staging extra; no E2E in GitHub Actions |
| 1.5 | 2026-09-01 | Canonical QA plans = `docs/epic/<epic>/plans/qa-planner/`; deprecate `docs/feature/<name>/` dual tree |
| 1.1 | 2026-08-08 | `traceability/` + archive; product ↔ contracts §11 |
| 1.4 | 2026-08-12 | PO sanity vs qa_plan linkage; docs-first step for qa_plan |
| 1.2 | 2026-08-08 | P0/P1 process alignment (skills, CI, INDEX statuses) |
| 1.0 | 2026-08-08 | Initial process (PO + SA workshop) |
