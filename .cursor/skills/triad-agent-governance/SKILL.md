---
name: triad-agent-governance
description: Shared governance contract for every triad role (planner, generator, auditor): scope, handoff packets, evidence, verdicts, policy precedence.
---

# Triad Agent Governance

Shared governance contract for all triad subagents (`planner`, `generator`, `auditor`).

## Use When

- Implementing or running any triad role (`planner` / `generator` / `auditor` on a `config.yaml` domain).
- Validating handoffs between triad roles.
- Auditing lane-specific gate compliance.

**Not this skill as a Base Contract:** optional roles `skill-factory`, `visual-qa-reviewer`, `security-review` are not domains. They must **not** fill `domain:` from `intake|requirements|architecture|design|contracts|infrastructure|backend|frontend|qa|runtime|acceptance|release` (`docs/process/config.yaml` → `domains[].id`). They may reuse the handoff YAML shape (`from` / `to` / `evidence_links`) without pretending to be a stage.

## Base Contract (Mandatory)

Each triad agent must declare and enforce:

1. `domain`: one of `intake|requirements|architecture|design|contracts|infrastructure|backend|frontend|qa|runtime|release` (`docs/process/config.yaml` → `domains[].id`)
2. `role`: one of `planner|generator|auditor`
3. `required_inputs`: canonical artifact list
4. `required_outputs`: canonical artifact list
5. `definition_of_done`: concise acceptance checks
6. `handoff_to`: explicit next triad role or `pipeline-orchestrator`

## Machine-Checkable Handoff Schema

Every transition writes/updates the following structure in pipeline context:

```yaml
handoff:
  from: "<domain-role>"
  to: "<domain-role-or-orchestrator>"
  input_complete: true
  output_complete: true
  evidence_links:
    - "docs/epic/<epic>/..."
  checked_by: "<agent-name>"
  checked_at: "<ISO-8601>"
  notes: ""
```

If either completeness flag is false:

- set `status: blocked`,
- set actionable `blocking_reason`,
- append `handoff_rejected` in `events.log`.

## Documentation: commit and push after agreement

When **`docs/`** changes are **agreed** with the user (content, artifact version, wording), the agent **commits** and **pushes** to **`origin`** on the current feature branch — **only** paths under **`docs/`** that the agent changed for that agreement. Do **not** bundle unrelated code/config into the same commit unless the user explicitly asks. Full rule: `.cursor/rules/docs-commit-after-agreement.mdc`.

## Role Responsibilities

### Planner

- Build execution plan and boundaries for its domain.
- Confirm prerequisites are explicit and testable.
- Do not finalize outputs owned by generator.

### Generator

- Produce artifacts/code exactly for planned scope.
- Record evidence paths for all outputs.
- Do not self-approve quality gate owned by auditor.

### Auditor

- Independently validate planner/generator outputs.
- Fail closed on missing evidence.
- Escalate to orchestrator with explicit gap list.

## Lane Policy Anchors

- `fast`: allow compact docs and merged checks, but preserve handoff schema.
- `standard`: full triad flow per domain when stage is active.
- `critical`: no gate skipping; all handoffs audited explicitly.

## Required Status Enum

- `blocked`
- `draft`
- `awaiting_approval`
- `executing`
- `verification`
- `done`
- `failed`

## Anti-Patterns

- Generator auditing its own output as final decision.
- Implicit handoff without evidence links.
- Stage advancement without state/event update.
- Lane downgrade without explicit user approval and event.

---

## Examples (детерминизм)

### Пример: валидный handoff после генератора

Ситуация: `requirements-generator` закончил черновик `REQUIREMENTS.md`.

```yaml
handoff:
  from: "requirements-generator"
  to: "requirements-auditor"
  input_complete: true
  output_complete: true
  evidence_links:
    - "docs/epic/payment-export/REQUIREMENTS.md"
    - "docs/epic/payment-export/plans/requirements-planner/sa-payment-export.md"
  checked_by: "requirements-generator"
  checked_at: "2026-04-14T12:00:00Z"
  notes: "UC-001..004 заполнены; Q-003 открыт — не блокирует аудит шаблона."
```

### Пример: блокировка из-за неполного входа

Ситуация: `architecture-planner` вызвали без утверждённых требований.

```yaml
handoff:
  from: "pipeline-orchestrator"
  to: "architecture-planner"
  input_complete: false
  output_complete: false
  evidence_links: []
  checked_by: "pipeline-orchestrator"
  checked_at: "2026-04-14T12:05:00Z"
  notes: ""
blocking_reason: "Отсутствует evidence_links на REQUIREMENTS.md после requirements-auditor; state.approvals.requirements != approved."
```

Ожидаемое действие: `status: blocked` в `state.yaml`, событие в `events.log`:

```text
2026-04-14T12:05:01Z | handoff_rejected | pipeline-orchestrator->architecture-planner | input_complete=false reason=missing_requirements_evidence
```

### Пример: фрагмент `events.log` (как писать)

```text
2026-04-14T10:00:00Z | stage_enter | requirements-planner | lane=standard
2026-04-14T10:15:00Z | stage_done | requirements-generator | artifact=REQUIREMENTS.md
2026-04-14T10:20:00Z | handoff_validated | requirements-generator->requirements-auditor | input_complete=true output_complete=true
2026-04-14T10:35:00Z | stage_done | requirements-auditor | verdict=rejected
2026-04-14T10:36:00Z | handoff_rejected | requirements-auditor->requirements-generator | reason=inbox_contradiction_FR-007
```

### Пример: «что считать evidence»

| Хорошо (ссылка на файл + что проверено) | Плохо |
| --- | --- |
| `docs/epic/<epic>/REQUIREMENTS.md` — проверена трассировка UC→FR | «Требования согласованы» без пути |
| `plans/architecture-generator/architecture.md` — раздел Library decision table | «Архитектура ок» |

### Пример: различие lane

- **`fast`**: handoff-схема не отменяется; допускается короче `notes` и один объединённый evidence-файл, но `input_complete`/`output_complete` остаются осмысленными.
- **`critical`**: каждый переход должен иметь явный `checked_by` и метку времени; при сомнении — `blocked`, а не «договоримся потом».

## Policy precedence (from the upstream framework)

Stack/project skills (`laravel-*`, `vue-*`, `*-delivery`, `*-gate`) add execution detail but must not weaken role separation, evidence requirements, verdict rules or hard gates. If instructions conflict, the core policy wins: record the conflict and block execution. Never infer approval from silence; never advance a stage from chat-only claims.

