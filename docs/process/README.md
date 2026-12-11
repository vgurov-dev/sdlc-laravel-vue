# Process

Lean process docs for Laravel + Vue delivery: docflow v2 (modules + increments) and 3-gate audit.

| File | Purpose |
| --- | --- |
| [`pipeline.md`](./pipeline.md) | Stages, lanes, orchestrator, gates, QA, PO eye, quick start |
| [`config.yaml`](./config.yaml) | Stage order, lanes, hard gates, lane modes, audit gates |
| [`docflow.md`](./docflow.md) | Module / increment structure and lifecycle, traceability |
| [`audit-gates.md`](./audit-gates.md) | Spec / Code / Acceptance gates, `verdicts.yaml`, deterministic release |
| [`rules.md`](./rules.md) | Verdict enum, generator/auditor rules, integration/security/Bruno/infra gates |
| [`glossary.md`](./glossary.md) | Terms |
| [`data-spec.md`](./data-spec.md) | Data spec: requirement → concept → column → contract → tests |
| [`model-routing.md`](./model-routing.md) / [`model-routing.yaml`](./model-routing.yaml) | Model tier per role, lanes, gates |
| [`project-profile-schema.md`](./project-profile-schema.md) | `project-profile.yaml` schema |
| [`process-kit-manifest.md`](./process-kit-manifest.md) | What to copy into a new repo |
| [`token-budget.json`](./token-budget.json) | Always-on context budget (`token-baseline.py --check`) |
| [`schemas/`](./schemas/) | `verdicts.schema.json`, `data-spec.schema.json` |

Templates: `docs/templates/module/` (module + increment), `docs/templates/arch/` (architecture skeleton). Kit internals (hooks, quality gates, migration safety, token baseline, roadmap): `docs/kit/`. TestOps: `docs/testops/`.

Agents: `.cursor/agents/<domain>-<role>.md`. On-demand roles: `config.yaml` → `orchestrator_optional_roles`.
