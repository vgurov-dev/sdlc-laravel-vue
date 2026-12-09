# Context map

Relationships between **pipeline stages** (delivery context).  
Product bounded contexts in code are downstream of **contracts** — see `docs/arch/ARCHITECTURE_VISION.md`.

Stage IDs match `config.yaml` → `domains[].id`.

---

## Upstream → downstream

```mermaid
flowchart LR
  intake --> requirements
  requirements --> architecture
  architecture --> design
  architecture --> contracts
  design --> contracts
  contracts --> infrastructure
  infrastructure --> backend
  infrastructure --> frontend
  contracts --> backend
  contracts --> frontend
  backend --> qa
  frontend --> qa
  qa --> runtime
  runtime --> release
```

`backend` and `frontend` may run in parallel (same order in `config.yaml`). `infrastructure` (order 6) runs before implementation when in scope. Orchestrator dispatches one **wave** per order step; order 7 may include both backend and frontend. QA (order 8) waits for both auditors when both are in scope. The QA triad **reports to the orchestrator** (`pipeline.md` § Orchestrator). **`frontend` domain** = Vue/Inertia only; **Filament admin UI** ships via **backend**. Playwright DoD is governed by **`browser_smoke`** (default required on `standard`/`critical` when any user-visible UI is in scope) — `frontend: skipped` does not waive it. GitHub Actions still does not run Playwright E2E.

Optional roles are **not** stages (see below). Do not put them on the domain flowchart.

---

## Integration style (between stages)

| From | To | Style | Artifact |
| --- | --- | --- | --- |
| requirements | architecture | **Conformist** | `REQUIREMENTS.md` + `traceability/*` — architecture must trace back |
| requirements | design | **Conformist** | `traceability/use-cases.md`, UC/FR/NFR/AC |
| architecture | contracts | **Conformist** | `architecture.md`, ADRs |
| design | contracts | **Optional input** | Figma / no-figma specs |
| contracts | backend, frontend | **Published language** | API/DB/Inertia contracts — implementers must not guess |
| contracts | infrastructure | **Published language** | platform constraints when infra in scope |
| infrastructure | backend, frontend, runtime | **Conformist** | compose/CI/deploy must be stable before app verification |
| backend, frontend | qa | **Conformist** | Code + tests; QA verifies against requirements + contracts |
| all prior | release | **Conformist** | `REPORT.md` aggregates risks and closure |

**Published language** = contracts stage. Changes after approval go through contract revision + re-audit, not silent drift in code.

---

## Optional roles (not domains)

`config.yaml` → `orchestrator_optional_roles`. They do not advance `current_stage`.

| Role | When | Artifact |
| --- | --- | --- |
| `visual-qa-reviewer` | after `frontend-auditor`, before qa visual P0 | `plans/qa-planner/visual-verdict.md` (required `standard`/`critical` when frontend in play; grandfathered by `artifact_gates.effective_at`) ; order probes → baseline → vision |
| `skill-factory` | user invoke only — never a wave | skills/agents/process docs; never `src/` |

Canonical recipe catalog (instance Design System — Layer 3, create per project; not a pipeline stage): `docs/platform/design-system/recipes/`.

---

## Hard gates (invariants)

From `config.yaml` (`before` = domain id; `artifact:` = CI file check, not domain order):

| Before / gate | Requires |
| --- | --- |
| `architecture` (any role) | `requirements-auditor` → `approved` |
| `contracts` (any role) | `architecture-auditor` → `approved` |
| `contracts` (any role) | `design-auditor` → `approved` unless `design: skipped` |
| `frontend` (any role) | `design-auditor` → `approved` unless `design: skipped` |
| `infrastructure` (lane `bootstrap`) | `architecture-auditor` → `approved` |
| `runtime` (lane `bootstrap`) | `infrastructure-auditor` → `approved` |
| `backend` (lanes `fast`/`standard`/`critical`) | `contracts-auditor` → `approved` (incl. `validate-data-spec --mode plan`) unless `contracts: skipped` |
| `release` (any role) | `acceptance-auditor` → `approved` unless `acceptance: skipped` |
| epic `done` | `release-auditor` → `approved` |
| artifact `screen-recipe` | `plans/design-generator/screen-recipe.md` when `design-auditor` `stage_done` on or after `artifact_gates.effective_at` |
| artifact `acceptance-checklist` / `acceptance-report` | `plans/acceptance-planner/acceptance-checklist.md`, `plans/acceptance-generator/acceptance-report.md` when `acceptance-auditor` `stage_done` |
| artifact `visual-verdict` | `plans/qa-planner/visual-verdict.md` on `standard`/`critical` when frontend in play and `qa-auditor` on or after `artifact_gates.effective_at` |

Deterministic content checks behind the gates: `validate-requirements-coverage.py` (SRC → FR → matrix → tests → acceptance rows), `validate-acceptance.py`, `validate-data-spec.py`, `ui-static-lint.py`, UI probes (`ui-probes` skill).

Waiver: `events.log` `artifact_gate_waived \| <id>`. Grandfather: `artifact_gates.effective_at`.

**Orchestrator rule:** when `infrastructure` is in epic scope, `runtime-generator` opens only after `infrastructure-auditor` → `approved` (bootstrap: also the hard_gate above).

---

## Delivery vs product

```mermaid
flowchart TB
  subgraph delivery [docs/process — delivery context]
    epic[Epic aggregate]
    stages[Stages / pods / gates]
  end

  subgraph product [docs/arch + src — product context]
    vision[ARCHITECTURE_VISION]
    code[Laravel / Vue]
  end

  epic --> stages
  stages -->|contract artifacts| code
  vision -->|constraints| stages
```

Delivery process does not replace product architecture — it governs **how** an epic moves from idea to merged code.
