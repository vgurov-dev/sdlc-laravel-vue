---
name: data-spec-contract
description: Data spec per epic — map every FR to a data concept with exactly one owner (DB column, derived, external), contract fields, readers, copies with parity tests, and tests; validate with validate-data-spec.py (plan for contracts, impl for backend/qa, merge into docs/arch/data-dictionary.yaml at release). Use when writing or auditing contracts, migrations, or denormalized copies.
---

# Data Spec Contract

Process doc: `docs/process/data-spec.md`. Template: `docs/templates/module/data-spec.yaml`. Schema: `docs/process/schemas/data-spec.schema.json`.
Output: `docs/modules/<module>/data-spec.yaml`. Dictionary: `docs/arch/data-dictionary.yaml` (merge only, never hand-edit).

## Why

The same value ends up in a column, an API field, a search index and a Vue label. Without one owner it drifts: two columns mean "total", the index lags behind, the label is hard-coded. The spec makes each value traceable FR → concept → column → contract → reader → copy → test, and the validator makes it fail-closed.

## Contracts planner / generator (`--mode plan`)

1. List every FR of the epic. Each FR goes to `concepts[].fr` **or** `non_data_fr: {FR: reason}` — nothing silent.
2. One concept per business value (`DC-<ENTITY>-<ATTR>`). Reuse an existing ID from `docs/arch/data-dictionary.yaml` before inventing one; a changed meaning → new ID + `supersedes`.
3. Owner:
   - `column` — `table.column` + `type` + `constraints`; one column ↔ one concept.
   - `derived` — `derived_from: [DC-…]` + `formula` (accessor, view, query) + `behavior_test`.
   - `external` — `source` (API, file, integration).
   - `generated: true` when a job/trigger writes it.
4. `contract[]` — contract file (relative to epic) + field name exactly as in the contract table.
5. `copies[]` — every denormalized copy (search index, cache, read table): `store`, `ref`, `sync` (event/job/trigger/on_read), `parity_test`; `refresh_required: true` for derived/generated owners.
6. `tests[]` — IDs from `module README.md (generate-module-docs.py)`. Add matrix rows first.
7. `forbid_literals` + `allow_in` for magic strings (status labels, formulas) that must live in one place.
8. Gate: `python3 scripts/ci/validate-data-spec.py --module <module> --mode plan` exit 0.

## Contracts auditor

- Run the plan gate yourself; any error → `rejected`. Paste the command and exit code into verdicts.yaml findings.
- Read the concepts against spec.yaml: meaning matches the FR text, units/currency/timezone stated, nullability matches the contract.
- Copies without a believable sync path (who refreshes the index after an import?) → `rejected` even if the validator is green.

## Backend generator / auditor, QA (`--mode impl`)

- Migrations create exactly the owner columns; extra columns go to `non_data_columns` with a reason.
- Readers (Resource, DTO, Filament column, Vue page) are listed and actually read the field.
- Parity tests exist for every copy (template for PG ↔ search index: `docs/process/data-spec.md` §6).
- Gate: `python3 scripts/ci/validate-data-spec.py --module <module> --mode impl --base origin/dev`
  (optional `--schema-json` from `information_schema.columns` on the stand for exact column checks).

## Release (`--mode merge`)

`python3 scripts/ci/validate-data-spec.py --module <module> --mode merge` writes `docs/arch/data-dictionary.yaml`; commit it with the release. CI runs `--mode merge --check`.

## Errors cheat sheet

| Code | Meaning | Fix |
| --- | --- | --- |
| DS2 | FR not covered / phantom FR | add concept or `non_data_fr` reason |
| DS3 | two owners / derived without source | merge concepts or make one derived |
| DS4 | copy without parity test / refresh | add `parity_test`, `refresh_required` |
| DS5/DI5 | test ID unknown | add matrix row or test with the ID |
| DS6 | contract field missing | align field names with contract table |
| DI1 | owner column not in migrations | migration or fix `ref` |
| DI3 | forbidden literal in src | move to enum / lang file in `allow_in` |
| DI4 | new column without concept | concept or `non_data_columns` |
| DM1/DM2 | dictionary conflict | `supersedes` or new ID |
