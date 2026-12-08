# Test ↔ Requirements traceability (PO sign-off)

**Role:** `qa-planner`  
**Epic:** `<epic-kebab-case>`  
**Status:** `draft` → PO sets `approvals.qa_plan: approved` in `pipeline/state.yaml`

**Canonical SSOT:** `docs/epic/<epic>/traceability/traceability-matrix.yaml` — this file is the **human-readable mirror** for PO review. Keep rows in sync; run `validate-traceability.py` before sign-off.

**Canonical QA plan path:** this file lives at `docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md`. **Deprecated:** `docs/feature/<name>/plans/qa-planner/` — do not create; not SSOT.

**Policy:** only **automated** coverage (`unit`, `integration`, `smoke`, `e2e-regression`, `bootstrap`) or explicit **`waived`** — no manual / MS-* as final state. Exploratory Playwright MCP is **not** listed here.

Process: `docs/process/traceability.md`, `docs/process/pipeline.md` (§ QA plan gate).

---

## Metadata

| Field | Value |
| --- | --- |
| REQUIREMENTS | `docs/epic/<epic>/REQUIREMENTS.md` |
| Matrix (YAML) | `docs/epic/<epic>/traceability/traceability-matrix.yaml` |
| QA plan | `docs/epic/<epic>/plans/qa-planner/<feature-name>.md` |
| Smoke spec | `docs/testops/smoke-specs/<epic>.md` (rows with `layer: smoke` only) |
| Regression spec | `docs/testops/e2e-regression-specs/<epic>.md` (when used) |
| Lane | `default` \| `bootstrap` |

---

## Traceability table

One row per **P0** requirement (FR / UC / BR / NFR / AC). P1/P2 may be summarized in matrix YAML; list critical rows here for PO.

| Req ID | Requirement (short) | Layer | Test ID | Path / artifact | CI | Status | Tags / notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FR-1.1 | UX: loading / empty / error on the list page | `integration` | `IT-DF-01` | `src/tests/Feature/DemoFeatureListTest.php` → `test_empty_query_returns_initial_ui_state` | yes | automated | `@epic:demo-feature @tier:P0 @uc:UC-DF-… @delta:none` |
| FR-1.2 | Grouped cards, badge «N items» | `smoke` | `SM-DF-02` | `tests/smoke/demo-feature/grouped-cards.spec.ts` | no | blocked | Smoke spec §…; `@layer:smoke` |
| FR-1.3 | Sort: price, lead time | `e2e-regression` | `REG-DF-03` | `tests/e2e/demo-feature/sort-price-leadtime.spec.ts` *(planned)* | no | blocked | Follow-up epic; `@layer:e2e-regression` |

### Column rules

| Column | Meaning |
| --- | --- |
| **Layer** | `unit` \| `integration` (`feature` = documented alias of `integration`) \| `smoke` \| `e2e-regression` \| `bootstrap` \| `waived` |
| **Test ID** | New rows: `IT-*` (PHPUnit Feature), `SM-*` (smoke; prefer `SM-<EPIC>-<nn>`), `REG-*` (regression), `BQA-*` (bootstrap). Legacy `FT-*` / `SMK-*` may remain until migration — **do not mint new**. Unit may omit id. **Forbidden:** `MS-*`, `TC-001`, `GAP-Q-*`. |
| **Layer** | `unit` \| `integration` \| `smoke` \| `e2e-regression` \| `bootstrap` \| `waived`. **`feature` is a deprecated alias of `integration`** — same path `src/tests/Feature/`; new rows use `integration`. |
| **Path** | Physical file + method/spec; for `blocked` — **planned** path |
| **CI** | GitHub Actions: `yes` / `no` |
| **Status** | `automated` \| `blocked` \| `waived` |
| **Tags** | Playwright/PHPUnit tags per `traceability.md` §4 + `@layer:smoke` or `@layer:e2e-regression` |

---

## PO approval (`qa_plan`)

Before **`qa-generator`** opens:

1. Every P0 row in YAML matrix has tests or `waiver`.
2. This file matches `traceability-matrix.yaml` (IDs, layers, status).
3. `python3 scripts/ci/validate-traceability.py --matrix docs/epic/<epic>/traceability/traceability-matrix.yaml` → exit 0.
4. PO sets `approvals.qa_plan: approved` and logs:

```text
<ISO-8601> | approval_granted | qa_plan | actor=product_owner
```

Lane **`bootstrap`:** `qa_plan` is **required** (not `skipped`).

---

## Revision

| Date | Author | Summary |
| --- | --- | --- |
| | qa-planner | Initial draft |
