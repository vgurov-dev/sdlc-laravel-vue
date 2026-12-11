# Documentation flow (docflow)

> **Origin:** the upstream framework `DOCFLOW.md`, adapted to this kit's flat epic layout.

How product and process documents move through a Laravel + Vue project.

```mermaid
flowchart TD
    IN[inbox: raw intent, any language] --> REC[recognition: existing / new epic?]
    IDX[docs/epic/INDEX.md registry] --> REC
    REC --> CTX[CONTEXT.md discovery pack]
    IN --> CTX
    CTX --> REQ[REQUIREMENTS.md + traceability/]
    REQ --> PLANS[plans/domain-role/ per triad]
    PLANS --> PIPE[pipeline/state.yaml + events.log]
    PROF[project-profile.yaml] --> PLANS
    TEST[docs/testops/] --> PLANS
    PIPE --> PR[PROCESS_REPORT.md optional final audit]
    PR --> REP[REPORT.md release report]
```

## Artifact sequence

| Stage | Primary artifacts |
| --- | --- |
| intake | recognition verdict, registry row, `inbox/`, intake plan |
| requirements | `CONTEXT.md`, `REQUIREMENTS.md`, `traceability/` (UC, BR, FR catalog, matrix) |
| architecture | `plans/architecture-generator/architecture.md` (+ NFR profile, threat boundaries) |
| design | spec / `screen-recipe.md` or explicit no-design decision |
| contracts | contract artifacts (routes, resources, Inertia props, events) |
| infrastructure | `platform.md`, CI/staging evidence |
| backend / frontend | plans + code, audit notes |
| qa / runtime | plans, QA run evidence, `visual-verdict.md` |
| final audit (optional) | `plans/final-audit/*.yaml`, `PROCESS_REPORT.md` |
| release | `REPORT.md` |

## Immutability rules

- **Inbox** is append-only input; downstream evidence must not depend on inbox paths.
- **CONTEXT.md** is the discovery baseline; material changes after architecture approval go back through requirements.
- **Risks and process observations** are immutable once emitted; dispositions are separate artifacts.
- A **frozen release candidate** is invalidated by any mutation (new candidate, new final audit).
- Archive paths (`docs/epic/archive/…`) are read-only history, outside validator scope.
