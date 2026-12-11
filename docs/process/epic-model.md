# Epic model and recognition (optional two-tier layout)

> **Origin:** the upstream framework (D-26/D-27/D-30). **Status in this kit: optional.** The kit's validators (`scripts/ci/validate-pipeline-auditors.py`, `validate-traceability.py`) assume the **flat layout** `docs/epic/<epic>/{pipeline,plans,traceability}`. The *recognition* part (do not mint a new epic for every task) works with the flat layout today; the *increment* layer needs validator support — adopt it only together with that change.

Related: [`pipeline.md`](./pipeline.md), [`glossary.md`](./glossary.md), skill `.cursor/skills/epic-recognition/SKILL.md`, templates `templates/epic-charter.md`, `templates/epic-index.md`, `templates/recognition.yaml`, schema `schemas/recognition.schema.json`.

## Problem it solves

When an epic is a *terminal unit of work* (one pipeline run), three things go wrong:

1. nothing asks "does this belong to an existing epic?" — intake accepts any slug;
2. there is no unit smaller than an epic — every fix or iteration becomes a new epic;
3. a `done` epic cannot absorb the next iteration on the same subsystem.

Result: uncontrolled epic proliferation and a fragmented docs tree.

## Two tiers

| Tier | Meaning | Lifecycle | Statuses |
| --- | --- | --- | --- |
| **Epic** | Long-lived **subsystem / submodule / service** container | Owner-managed; survives releases | `proposed` → `active` → `retired` |
| **Increment** | One pipeline run (intake → release) inside an epic | Terminal; the unit of work | pipeline statuses (`draft` … `done`/`failed`) |

An epic is never "completed" by the pipeline; `done` applies to increments. `retired` is an explicit owner decision recorded in the charter and the registry.

### Boundary criteria — a new epic only if all hold

1. **Distinct ownership** — own bounded context (subsystem/service), not a slice of an existing one.
2. **Distinct contract surface** — contracts that no existing epic owns.
3. **Independent lifecycle** — can be delivered and retired independently.

Anti-criteria (→ existing epic): change request, bugfix, iteration, extension; requirements that trace to an existing charter; a task that merely *touches* several subsystems (it belongs to the epic owning the primary changed contract).

## Recognition gate (intake)

Every piece of work starts with a verdict, produced by the intake triad with `epic-recognition`:

| Verdict | Effect |
| --- | --- |
| `existing_epic` | work continues in that epic (flat layout: extend/follow-up; increment layout: new increment) |
| `new_epic` | registry row (+ charter) in the same change; **owner approval** before requirements open |
| `not_pipeline_work` | no pipeline run; the disposition says where the intent goes |

Recorded in `docs/epic/<epic>/pipeline/recognition.yaml`, verified by `intake-auditor` (advisory in this kit).

## Layouts

**Flat (kit default, validated by CI):**

```
docs/epic/INDEX.md
docs/epic/<epic>/{pipeline/, plans/, traceability/, REQUIREMENTS.md, REPORT.md}
```

**Increment layout (optional, requires validator changes):**

```
docs/epic/INDEX.md                    # registry (mandatory)
docs/epic/<epic>/EPIC.md              # charter: boundary, owned contracts, non-goals, status history
docs/epic/<epic>/increments/<NNN-slug>/
  inbox/  CONTEXT.md  REQUIREMENTS.md
  pipeline/{recognition.yaml,state.yaml,events.log}
  plans/<domain>-<role>/  REPORT.md
```

Increment ids: kebab-case, unique inside the epic, ordered (`001-initial-delivery`, `002-phone-prefix-fix`). Lanes, gates and `scope_overrides` operate per increment; release closes an increment, not the epic. Never reuse another increment's evidence silently.

## Registry and charter

- **Registry** `docs/epic/INDEX.md` — one row per epic (slug, status, charter link). Template: `templates/epic-index.md`.
- **Charter** `docs/epic/<epic>/EPIC.md` — boundary, owned contracts, non-goals, status history. Template: `templates/epic-charter.md`.
- A `new_epic` verdict without a same-change registry row is invalid. Retired epics stay listed and reject new work until re-activated by the owner.

## Close-and-compact

Also described in [`pipeline.md`](./pipeline.md#close-and-compact) — after an epic/increment is `done`, keep living SSOT in place, archive superseded drafts to `docs/epic/archive/<epic>/<YYYY-MM-DD>/`, never create parallel `second-cycle/` trees (revise in place or open the next increment).
