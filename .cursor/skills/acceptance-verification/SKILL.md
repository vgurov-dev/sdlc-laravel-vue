---
name: acceptance-verification
description: Acceptance stage triad — freeze an acceptance checklist from every requirement ID (incl. micro-requirements) right after requirements-auditor, collect evidence per row after runtime, and approve only when no P0 row is not_verified/not_implemented. Deterministic checks — validate-requirements-coverage.py, validate-acceptance.py. Acceptance never edits code.
---

# Acceptance Verification

Process doc: `docs/process/acceptance.md`. Templates: `docs/templates/acceptance-planner/acceptance-checklist.md`, `docs/templates/acceptance-generator/acceptance-report.md`, `docs/templates/acceptance-generator/customer-remarks-registry.md`.

## Timeline

| When | Role | Output |
| --- | --- | --- |
| right after `requirements-auditor` approved (early planner) | `acceptance-planner` | `plans/acceptance-planner/acceptance-checklist.md` — frozen scope contract |
| after runtime, before release | `acceptance-generator` | `plans/acceptance-generator/acceptance-report.md` (+ remarks registry) |
| same wave | `acceptance-auditor` | `plans/acceptance-auditor/audit-notes.md` (ACA-01…05) |
| after fixes | same triad | reverify wave over gap rows only |

## Planner — freeze the checklist

1. Source = `REQUIREMENTS.md` + `traceability/*` + `traceability/source-inventory.md` (SRC-IDs from `scripts/ci/src-inventory.py`).
2. One `ACC-NNN` row per verifiable statement; **copy the requirement text verbatim** (no paraphrase — paraphrase is where micro-requirements disappear).
3. Micro-requirement sweep: texts/labels, column order, formats (date, money, phone), defaults, sort orders, empty-state copy, limits, validation messages. Each gets its own row.
4. Every FR/NFR ID appears in at least one row; P0 for anything the PO named; `How verified` names the layer (PHPUnit, Playwright, stand check with screenshot, data-spec parity test).
5. Gate: `python3 scripts/ci/validate-requirements-coverage.py --epic <epic> --stage acceptance-plan` exit 0.

After freeze, rows change only via the checklist change log with a PO ref (`Q-NNN`).

## Generator — evidence per row (never edits code)

- Status: `implemented` | `partial` | `not_implemented` | `not_verified` | `disputed`. Result / Gap / Evidence columns are separate.
- Evidence is machine-resolvable: test ID present in the traceability matrix, repo path (log, screenshot, report), commit SHA, or URL. "Checked on stand" without a path is not evidence.
- Run on the compose stand (same SHA as QA). Record the SHA in the report header.
- Customer remarks (`REM-NNN`) from PO/QA feedback go to the registry with owner + status.
- Gate: `python3 scripts/ci/validate-acceptance.py --epic <epic>` exit 0.

## Auditor — fail closed

- ACA-01 coverage validator green · ACA-02 acceptance validator green · ACA-03 re-run ≥ 3 P0 rows yourself (all if fewer), list commands · ACA-04 zero P0 `not_verified`/`not_implemented`; `partial`/`disputed` only with PO decision ref · ACA-05 remarks closed or carried with owner.
- Fill «Not checked / Unknowns» honestly; a P0 there forbids `approved` (CI A10).
- `rejected` → gap rows routed to the owning domain (backend/frontend/qa) as a reverify wave via the orchestrator.

## Must not

- Edit `src/`, tests or other domains' artifacts; open implementation waves without PO.
- Merge rows to make the table shorter; mark a row `implemented` from a test name alone without its result.
