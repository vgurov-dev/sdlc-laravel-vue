# Pipeline

How a feature moves from intent to a merged PR in `dev`. Config: `docs/process/config.yaml` (stages, lanes, optional roles). Documents: `docs/process/docflow.md`. Audit: `docs/process/audit-gates.md`. Role rules: `docs/process/rules.md`. Models: `docs/process/model-routing.md`.

Agents and CI touch **dev/stand only**, never prod.

## Stages and roles

10 stages in `config.yaml` order (13 agents in `.cursor/agents/`):

`spec-author` → `architect` → `design-author` → **`spec-gate`** → `infra-author` → `backend-dev` ∥ `frontend-dev` → `qa-author` → **`code-gate`** → (`visual-qa-reviewer`) → **`acceptance-gate`**

| Role | Does | Does not |
| --- | --- | --- |
| author (`spec-author`, `architect`, `design-author`, `infra-author`, `backend-dev`, `frontend-dev`, `qa-author`) | plan section in `brief.md` + artifact / code in one pass | self-approve |
| gate (`spec-gate`, `code-gate`, `acceptance-gate`) | checklist verdict in `verdicts.yaml` (fail-closed) | patch outputs |

Outside stages: `pipeline-orchestrator`, `visual-qa-reviewer` (UI evidence before `acceptance-gate`), `skill-factory` (user-invoked only, never writes `src/`), on-demand `security-review`. Runtime and release are scripts, not agents: stand checks in CI and `validate-verdicts.py --release-ready`.

## Lanes

| Lane | Use | Gates |
| --- | --- | --- |
| `fast` | small, low-risk | Code only |
| `standard` | default | Spec + Code + Acceptance |
| `critical` | auth, money, data migrations | as standard |
| `bootstrap` | greenfield repo | Spec + Code; `infra-author` required, design skipped |

UI work (`src/resources/js/**`, Filament screens, UI requirements) always runs `design-author` (`scope_overrides.design: required`).

## Orchestrator

`pipeline-orchestrator` is the control plane:

1. Owns `increments/<NNN-slug>/pipeline/state.yaml` and append-only `events.log`.
2. Advances **one wave** at a time via `python3 .cursor/scripts/next-wave.py --increment <module>/<NNN-slug>`: serial between orders, parallel within an order (`parallel_with`); a rejected gate sends work back to its authors.
3. Never opens code stages before `spec-gate` approved (where the lane has it), nor `acceptance-gate` before `code-gate` approved.
4. Works the GitHub `orchestrator` issue queue in chunks; In Progress = issue comment; no issue close without PO yes; daily report covers orchestrator-labeled feature PRs only.
5. Does not merge while PO eye, red checks or open blockers remain. Waivers need explicit PO ok and an `events.log` line.

`events.log` lines: `<ISO time> | <event> | <role> | key=value…` — `stage_enter`, `stage_done … verdict=<approved|rejected|blocked>`, `artifact_gate_waived`, `pipeline_reopened`, `plans_compacted`.

`state.yaml` status enum: `pending`, `in_progress`, `approved`, `rejected`, `blocked`, `failed`, `skipped`, `done`.

## Gates

- **Gate verdicts:** `approved` only with evidence; missing prerequisites or runtime → `blocked`; fixable gaps → `rejected`. Next order opens only after `approved`.
- **3 LLM gates** per increment (Spec → Code → Acceptance) write `increments/<NNN>/verdicts.yaml`; release = `validate-verdicts.py --release-ready` (no LLM), run by CI job `gate-verdicts` on PRs into `main`/`dev`, plus release notes from `generate-release-notes.py` (`audit-gates.md` § Release).
- **T0 first:** gates read `git diff` + validator output, not prose reports.

## QA

- QA plan (`brief.md` § QA) covers every P0 requirement per layer (unit / integration / smoke) and the authz matrix before `backend-dev` / `frontend-dev` start.
- Primary run in the **Cursor environment** on the PR branch: PHPUnit + approved Playwright smoke. **QA run evidence** = environment, git SHA, commands, pass/fail counts — in the PR. «Ran it on the stand» is not evidence → `code-gate` `blocked`.
- SQL-touching integration tests (`src/tests/Feature/`) need pgsql proof (sqlite green ≠ production DB). Livewire/UI tests `assertDontSee` catch-all error copy, not only HTTP 200.
- Playwright E2E is not added to GitHub Actions; CI runs static checks, PHPUnit, migration safety, typecheck.
- PO-found defects go to `qa-author` first (failing test), then dev. They are bugs, not waivers.

## PO eye and merge

1. Pre-PO-eye consistency pack: gates approved, `visual-qa-reviewer` verdict for user-visible UI, screenshots in the PR.
2. PO visual check on the PR branch (dev stand) before merge.
3. Pre-merge full regression on the integration branch; red tests are reported (name, log, this-PR vs pre-existing), never "fixed" without a PO command.
4. PR into `dev`: CI green, reviewers per CODEOWNERS. Admin Filament screens follow `filament-livewire-patterns` (ADM-*).

## Close

After the release gate is green: consolidate the increment delta into the module (`docflow.md` § lifecycle), regenerate module README, log `plans_compacted`. A new increment = new `increments/<NNN>/` + `pipeline_reopened`, never a second plan tree.

## Quick start (Cursor)

`text
Запускаем pipeline для модуля <module>, инкремент <NNN-slug>.
Роль: pipeline-orchestrator. Лейн: standard (если не укажу иное).
Создай/обнови docs/modules/<module>/increments/<NNN-slug>/pipeline/state.yaml и events.log,
brief.md + delta.yaml.
Веди по docs/process/pipeline.md и config.yaml; стоп на approval-gates.
`

Healthy run: one wave per turn, `next-wave.py` output quoted, verdict logged per gate, no stage skipped silently.
