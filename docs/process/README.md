# Process configuration

Delivery pipeline for `docs/epic/<epic>/`. Product architecture lives in `docs/arch/` (`ARCHITECTURE_VISION.md`, `ADR.md`, `nfr-profile.md`, `threat-boundaries.md`, `data-dictionary.yaml`; skeleton `docs/templates/arch/`).

## Files

| File | Purpose |
| --- | --- |
| [`config.yaml`](./config.yaml) | **Configure** stage order, lanes, hard gates |
| [`pipeline.md`](./pipeline.md) | Flow, artifacts, close-and-compact, **orchestrator control plane**, Cursor commands, **QA execution**, **PO eye**, Playwright DoD vs CI |
| [`admin-panel-screens.md`](./admin-panel-screens.md) | Admin-panel (Filament) gates: lifecycle redirects (ADM-LIFE), typography (ADM-TYPE), chrome, 1:1 sort, destructive password/roles |
| [`traceability.md`](./traceability.md) | UC/BR/matrix, tags, docs-first, archive |
| [`handoff-to-dev.md`](./handoff-to-dev.md) | Developer memo after traceability merge; impl vs TestOps docs PR; PO eye |
| [`rules.md`](./rules.md) | Skills per role, verdict enum, generator/auditor rules |
| [`glossary.md`](./glossary.md) | Ubiquitous language (epic, stage, gate, **PO eye**, orchestrator queue, …) |
| [`context-map.md`](./context-map.md) | Stage relationships and integration styles |
| [`templates/`](./templates/) | `audit-notes.md`, `handoff.md`, `report.md` |
| [`infrastructure-triad.md`](./infrastructure-triad.md) | Infrastructure domain design (activated; order 6) |
| [`process-reusability.md`](./process-reusability.md) | Greenfield bootstrap: lane `bootstrap`, profile, kit (R1–R6) |
| [`process-kit-manifest.md`](./process-kit-manifest.md) | Transfer manifest — copy kit to new repo, first 5 PRs |
| [`project-profile-schema.md`](./project-profile-schema.md) | `project-profile.yaml` schema (repo root) |
| [`principles.md`](./principles.md) | Non-negotiables and decision record (from the upstream framework) |
| [`docflow.md`](./docflow.md) | How documents flow: inbox → CONTEXT → requirements → plans → report; immutability rules |
| [`handoff-checklist.md`](./handoff-checklist.md) | Planner/generator/auditor preflight, owner touchpoints, PR-wave separation, pre-merge verification |
| [`onboarding.md`](./onboarding.md) | New-project interview, platform-bootstrap checklist, kit upgrade |
| [`epic-model.md`](./epic-model.md) | *Optional:* epic vs increment, recognition gate, charter/registry |
| [`final-audit-and-process-feedback.md`](./final-audit-and-process-feedback.md) | *Optional:* frozen candidate, final audit, risks, process observations |
| [`acceptance.md`](./acceptance.md) | Acceptance stage: frozen checklist from every requirement, evidence per row, fail-closed before release |
| [`data-spec.md`](./data-spec.md) | Data spec: FR → concept → owner column → contract → copies → tests; `docs/arch/data-dictionary.yaml` |
| [`model-routing.md`](./model-routing.md) | Model tier per role (`model-routing.yaml` → agent `model:`) |
| [`schemas/`](./schemas/) | JSON Schemas for the optional artifacts (recognition, risk, observation, final audit, evidence manifest, process report) |
| [`../testops/`](../testops/) | TestOps templates: strategy, merge/isolation, smoke-spec template |

**Terminology:** pipeline **stage** = `domain` id in `config.yaml` = prefix in `<domain>-<role>` agents. See glossary — do not confuse with product **bounded context** in code.

## Agents

Хуки, guard'ы и валидаторы, не зависящие от дисциплины агента: [`hooks-and-guards.md`](./hooks-and-guards.md). Бюджет контекста: [`token-baseline.md`](./token-baseline.md).

Runtime definitions: `.cursor/agents/<domain>-<role>.md` — must match `rules.md`.

On-demand (not domains): `skill-factory`, `visual-qa-reviewer`, `security-review` — `config.yaml` → `orchestrator_optional_roles`.

**Orchestrator** is the delivery control plane (`pipeline.md` § Orchestrator) — GitHub `orchestrator` queue, **PO eye**, QA triad reporting — not only `current_stage`.

## Epic artifacts

```
docs/epic/<epic>/
├── pipeline/state.yaml
├── pipeline/events.log
├── REQUIREMENTS.md          # рамка + ссылки на traceability/
├── traceability/            # активные UC, BR, FR catalog, matrix
│   ├── normative-fr-catalog.md
│   ├── use-cases.md
│   ├── business-rules.md
│   ├── nfr-matrix.md
│   ├── traceability-matrix.yaml
│   ├── waiver-registry.md
│   └── CHANGELOG.md
├── plans/<domain>-<role>/
└── REPORT.md

docs/epic/archive/<epic>/<YYYY-MM-DD>/   # суперседед снимки
```

Plan templates: `docs/templates/<domain>-<role>/`. Epic traceability template: `docs/templates/epic/traceability-package.md`.
