# Epic registry

<!-- Canonical docs/epic/INDEX.md. Recognition input: intake reads this file
     before any verdict. One row per epic; status mirrors EPIC.md. -->

| Epic | Kind | Status | Active increments | Charter |
| --- | --- | --- | --- | --- |
| <epic> | subsystem | active | 002-<slug> | [EPIC.md](./<epic>/EPIC.md) |

## Rules

- Every epic directory has exactly one row; every row links a charter.
- `new_epic` recognition verdicts add the row and charter in the same change.
- Retired epics stay listed (status `retired`) and reject new increments.
