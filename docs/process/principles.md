# Process principles and decision record

> **Origin:** the upstream framework `DECISIONS.md` + README non-negotiables, trimmed to what applies to a Laravel + Vue repository driven by Cursor agents. Use it as the "why" behind `config.yaml`, `rules.md` and the skills. Changing a principle = add a new row with rationale (do not silently edit).

## Non-negotiables

1. **Triad per domain:** planner → generator → auditor (fail-closed). A role never approves its own work.
2. **Only the orchestrator advances `current_stage`.** It is a control plane: it validates handoffs, evaluates gates, records events; it produces no domain artifacts and never alters auditor judgments.
3. **Verdicts are `approved | rejected | blocked`**, every `approved` backed by resolvable evidence links.
4. **Human approval gates** for architecture, security and QA (plus visual sign-off — "PO eye" / `owner_eye` — on user-visible UI). Agents may not self-waive them.
5. **Security is a core mandate** for every epic (`application-security-gate`, `platform-security-baseline`, `architecture-threat-boundaries`), not a framework-specific add-on.
6. **TestOps is core:** smoke specs, testing strategy and merge/isolation policy (`docs/testops/`).
7. **CI blocks merge** without green required checks and an approved `qa-auditor` verdict.
8. **Core policy ≠ project execution.** Abstract policy skills (what "conformity" means) are separate from stack skills (how to run it with Laravel/Vue). Stack skills may not weaken policy.
9. **Auditor process observations never mutate skills automatically.** Owner approval → explicit apply list → PR (`skill-factory`).
10. **Documentation flow is one-directional and immutable where it matters:** inbox is append-only input, CONTEXT.md is the discovery baseline, observations/risks are immutable once emitted, dispositions are separate artifacts. See `docflow.md`.

## Decision record (selected)

| # | Topic | Decision | Applies in this kit as |
| --- | --- | --- | --- |
| D-02 | Versioning | Semver; consumers pin a version | tag the kit repo, record the adopted tag in `docs/process/config.yaml` header comment |
| D-03 | Language | English for core process docs; raw intent may be Russian (`inbox/`) | process docs EN, epic artifacts per project policy |
| D-08 | Infrastructure | Core, scope-activated triad domain (not a project overlay) | `infrastructure-*` agents, order 6 |
| D-09 | Security | Mandatory core gate for every project | `application-security-gate` in backend/qa/infra roles |
| D-10 | Human gates | Architecture, Security, QA — explicit owner sign-off | `state.yaml` `approvals.*` + PO eye |
| D-12 | TestOps | Core for all projects | `docs/testops/` templates |
| D-13 | CI enforcement | Merge blocked without qa-auditor `approved` + smoke green | required checks in branch protection |
| D-14 | Observability | Per-project architect decision, not onboarding default | `observability-platform-gate` only when architecture asks |
| D-19 | Distribution | Fork/copy seed, not a runtime dependency; provenance recorded | copy the kit, keep the adopted version/commit in your repo |
| D-20/22 | Process learning | Observations → owner approval → change via skill factory | `final-audit-and-process-feedback.md` |
| D-21 | Final audit | All active auditors review one frozen candidate; orchestrator aggregates mechanically | optional module |
| D-24 | Platform bootstrap | First epic: secure platform, blocking CI, TestOps in CI, staging CD | lane `bootstrap` |
| D-26/27 | Epic model | Epic = long-lived container; unit of work = increment; recognition gate before requirements | `epic-model.md` (optional layout), `epic-recognition` skill |
| D-28 | UI compiler | design compiles `screen-recipe.md`; frontend proves it deterministically (`ui-probes`, `data-ui` UI-IDs); `visual-qa-reviewer` → `visual-verdict.md` before QA | already in kit (`design-*`, `visual-qa-gate`) |
| D-29 | Production-parity QA | QA evidence = environment + git SHA + commands + counts; SQL tests on the production DB engine; assert no catch-all error UI state; full-suite regression classified; owner eye on UI | `qa-workflow`, `release-risk-closure`, `pipeline.md` |
| D-30 | Close-and-compact | Archive superseded drafts; never parallel `second-cycle/` trees; separate docs / impl / smoke-spec PRs | `pipeline.md` § Close-and-compact |
