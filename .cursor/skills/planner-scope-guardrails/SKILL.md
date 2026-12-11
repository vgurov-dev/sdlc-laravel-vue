---
name: planner-scope-guardrails
description: Cross-domain planner skill enforcing bounded scope, explicit non-goals, prerequisites, and handoff-ready planning constraints.
---

# Planner Scope Guardrails

## Trigger

Activate in every `*-planner` stage.

## Target roles

- all `*-planner` triad agents

## Workflow

1. Define goal, scope boundary, and non-goals.
2. List explicit prerequisites and dependencies.
3. Define expected generator outputs and auditor reject criteria.
4. Record risks and constraints by lane.

## Output contract

- Plan artifact in `docs/modules/<module>/increments/<NNN>/brief.md`.
- Handoff packet to `<domain>-generator`.

## Must

- Include bounded scope and explicit non-goals.
- Include dependencies with ownership.
- Include clear reject criteria for downstream auditor.

## Must Not

- Expand scope across domains implicitly.
- Leave “to be decided” on mandatory plan axes.
- Hand off plan with hidden assumptions.

## Acceptance Checks

- Generator can execute plan without assumptions.
- Auditor can test completion criteria from plan text.
- Non-goals prevent foreseeable scope creep.

## Borderline Cases

- In fast lane, compact plan allowed but non-goals and prerequisites remain mandatory.
- Urgent hotfix plans may reduce detail only if risk note is explicit.

## Failure / Blocked Response

- Missing prerequisites -> `blocked`.
- Contradictory constraints -> `failed` with alternative scope proposals.

## References

- https://www.atlassian.com/work-management/project-management/project-scope
- https://sre.google/sre-book/reliable-product-launches/

---

## Пример: каркас плана (любой `*-planner`)

Такой шаблон снижает «размытый» handoff. Пути — ориентировочные.

```markdown
# Plan: <domain> / <feature-name>

## Goal
Одно предложение: что должно быть достигнуто после generator+auditor.

## In scope
- …
- …

## Out of scope (non-goals)
- …
- …

## Prerequisites (обязательные входы)
| Артефакт | Где лежит | Статус |
| --- | --- | --- |
| spec.yaml | docs/modules/.../ | approved |
| architecture.md | …/docs/modules/<module>/increments/<NNN>/brief.md | N/A на этом этапе |

## Expected generator outputs
- Файл A: назначение
- Файл B: назначение

## Auditor reject criteria (явно)
- Отклонить, если нет ссылки на UC/FR в …
- Отклонить, если не заполнена таблица …

## Risks and assumptions
- Риск: … Митигация: …

## Handoff
- `handoff_to: <domain>-generator`
```

### Пример: плохой план (что не допускать)

```markdown
## Goal
Сделать хорошо.

## In scope
Всё по фиче.

## Prerequisites
Требования будут позже.
```

Такой план **нельзя** передавать генератору: нет границ, нет критериев отклонения, prerequisites не проверяемы.

### Пример: согласование с lane

- **`fast`:** non-goals и prerequisites всё равно обязательны; можно сократить таблицу prerequisites до 2–3 строк.
- **`critical`:** для каждого prerequisite укажи **как** auditor проверит выполнение (столбец «как проверить»).
