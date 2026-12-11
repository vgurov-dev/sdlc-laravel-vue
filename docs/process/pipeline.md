# Pipeline

How a feature moves from intent to a merged PR in `dev`. Config: `docs/process/config.yaml` (stages, lanes, hard gates). Documents: `docs/process/docflow.md`. Audit: `docs/process/audit-gates.md`. Role rules: `docs/process/rules.md`. Models: `docs/process/model-routing.md`.

Agents and CI touch **dev/stand only**, never prod.

## Stages and triads

12 stages in `config.yaml` order: intake → requirements → architecture → design → contracts → infrastructure → backend ∥ frontend → qa → runtime → acceptance → release. Each stage = triad `<domain>-planner` → `<domain>-generator` → `<domain>-auditor` (`.cursor/agents/`).

| Role | Does | Does not |
| --- | --- | --- |
| planner | scope + plan section in `brief.md` | write code |
| generator | artifact / code + evidence | self-approve |
| auditor | checklist verdict (fail-closed) | patch outputs |

Optional (not stages): `pipeline-orchestrator`, `visual-qa-reviewer` (UI evidence), `skill-factory` (user-invoked only, never writes `src/`), on-demand `security-review`.

## Lanes

| Lane | Use | Mode |
| --- | --- | --- |
| `fast` | small, low-risk | planner+generator merged (`lane_modes.fast`); Code gate only |
| `standard` | default | full triads; Spec + Code + Acceptance gates |
| `critical` | auth, money, data migrations | as standard, nothing optional |
| `bootstrap` | greenfield repo | `order_overrides.bootstrap`; design skipped |

UI work (`src/resources/js/**`, Filament screens, UI requirements) always runs design, even on `fast` (`scope_overrides.design: required`). `hard_gates` apply to every lane.

## Orchestrator

`pipeline-orchestrator` is the control plane:

1. Owns `increments/<NNN-slug>/pipeline/state.yaml` and append-only `events.log`.
2. Advances **one wave** at a time via `python3 .cursor/scripts/next-wave.py --increment <module>/<NNN-slug>`: serial between orders, parallel within an order (`parallel_with`), early planners (`planner_after`).
3. Never opens a stage whose `hard_gates` prerequisite is not `approved` (e.g. design before contracts/frontend, contracts before backend, infrastructure before runtime, acceptance before release).
4. Works the GitHub `orchestrator` issue queue in chunks; In Progress = issue comment; no issue close without PO yes; daily report covers orchestrator-labeled feature PRs only.
5. Does not merge while PO eye, red checks or open blockers remain. Waivers need explicit PO ok and an `events.log` line.

`events.log` lines: `<ISO time> | <event> | <role> | key=value…` — `stage_enter`, `stage_done … verdict=<approved|rejected|blocked>`, `artifact_gate_waived`, `pipeline_reopened`, `plans_compacted`.

`state.yaml` status enum: `pending`, `in_progress`, `approved`, `rejected`, `blocked`, `failed`, `skipped`, `done`.

## Gates

- **Auditor verdicts:** `approved` only with evidence; missing prerequisites or runtime → `blocked`; fixable gaps → `rejected`. Next order opens only after `approved`.
- **3 LLM gates** per increment (Spec → Code → Acceptance) write `increments/<NNN>/verdicts.yaml`; release = `validate-verdicts.py --release-ready` (no LLM).
- **T0 first:** gates read `git diff` + validator output, not prose reports.

## QA

- QA plan (`brief.md` § QA) covers every P0 requirement per layer (unit / integration / smoke) and the authz matrix before backend/frontend generators start.
- Primary run in the **Cursor environment** on the PR branch: PHPUnit + approved Playwright smoke. **QA run evidence** = environment, git SHA, commands, pass/fail counts — in the PR. «Ran it on the stand» is not evidence → `qa-auditor` `blocked`.
- SQL-touching integration tests (`src/tests/Feature/`) need pgsql proof (sqlite green ≠ production DB). Livewire/UI tests `assertDontSee` catch-all error copy, not only HTTP 200.
- Playwright E2E is not added to GitHub Actions; CI runs static checks, PHPUnit, migration safety, typecheck.
- PO-found defects go to the QA triad first (failing test), then dev. They are bugs, not waivers.

## PO eye and merge

1. Pre-PO-eye consistency pack: auditors approved, `visual-qa-reviewer` verdict for user-visible UI, screenshots in the PR.
2. PO visual check on the PR branch (dev stand) before merge.
3. Pre-merge full regression on the integration branch; red tests are reported (name, log, this-PR vs pre-existing), never "fixed" without a PO command.
4. PR into `dev`: CI green, reviewers per CODEOWNERS. Admin Filament screens follow `filament-livewire-patterns` (ADM-*).

## Close

After release `approved`: consolidate the increment delta into the module (`docflow.md` § lifecycle), regenerate module README, log `plans_compacted`. A new increment = new `increments/<NNN>/` + `pipeline_reopened`, never a second plan tree.

## Quick start (Cursor)

```text
Запускаем pipeline для модуля <module>, инкремент <NNN-slug>.
Роль: pipeline-orchestrator. Лейн: standard (если не укажу иное).
Создай/обнови docs/modules/<module>/increments/<NNN-slug>/pipeline/state.yaml и events.log,
brief.md + delta.yaml.
Веди по docs/process/pipeline.md и config.yaml; стоп на approval-gates.
```

Healthy run: one wave per turn, `next-wave.py` output quoted, verdict logged per auditor, no stage skipped silently.
