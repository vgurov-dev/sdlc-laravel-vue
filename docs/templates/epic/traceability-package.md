# Epic traceability package template

Copy to `docs/epic/<epic>/traceability/`. Process: `docs/process/traceability.md`.

## Directory

```
docs/epic/<epic>/
  REQUIREMENTS.md                 # индекс; ссылки на traceability/
  traceability/
    normative-fr-catalog.md
    use-cases.md
    business-rules.md
    nfr-matrix.md
    traceability-matrix.yaml
    waiver-registry.md
    CHANGELOG.md
```

## Document header (each file)

| Field | Value |
| --- | --- |
| Epic | `<epic>` |
| Status | `draft` \| `po-sanity` \| `qa-review` \| `approved` |
| Version | 0.1 |
| Parent ТЗ | `docs/artefacts/<normative-spec>.pdf` |

## traceability-matrix.yaml (minimal schema)

```yaml
version: 1
epic: demo-feature
entries:
  - fr: FR-4.8
    uc: UC-CAT-003
    uc_meta:
      screen: filters
      type: UI-SCREEN
    br: BR-CAT-FR-4.8-01
    semantic: semantic:offer.hidden.public-excluded
    tier: P0
    ac: AC-1
    tests:
      - id: SM-CF-01
        layer: smoke
        tags:
          epic: demo-feature
          tier: P0
          uc: UC-CAT-003
          br: BR-CAT-FR-4.8-01
          semantic: semantic:offer.hidden.public-excluded
          delta: none
      - id: IT-CAT-01
        layer: integration
        tags:
          epic: demo-feature
          tier: P0
          uc: UC-CAT-003
          br: BR-CAT-FR-4.8-01
          delta: none
    waiver: null
```

New `tests[].id`: smoke `SM-*`, PHPUnit Feature `IT-*`, regression `REG-*`. Do not mint `SMK-*`, `FT-*`, `TC-001`, `MS-*`. `feature` is an alias of `integration`. See `docs/process/traceability.md` §2.

New PHPUnit Feature-directory rows: `tests[].layer: integration` (not `feature` — deprecated alias). Path remains `src/tests/Feature/`. Mass-rename of living `layer: feature` is a follow-up.

## Smoke spec

Draft in same docs PR: `docs/testops/smoke-specs/<epic>.md` (`@layer:smoke`).

## Regression spec (optional)

When matrix rows use `layer: e2e-regression`: `docs/testops/e2e-regression-specs/<epic>.md`.

## PO mirror (qa_plan)

`docs/epic/<epic>/plans/qa-planner/test-requirements-traceability.md` — template `docs/templates/qa-planner/test-requirements-traceability.md`. Canonical QA plans live **only** under `docs/epic/<epic>/plans/qa-planner/` — **not** `docs/feature/<name>/`.

## Superseded content

Move previous `traceability/` to `docs/epic/archive/<epic>/<YYYY-MM-DD>/` — do not keep old tree in active epic.
