---
name: requirements-architecture-management
description: Manage product requirements as a system analyst in docflow v2. Use when turning an intake brief into module spec.yaml requirements + acceptance criteria and an increment delta.yaml, keeping IDs stable and traceable via #[Implements]/#[Covers]. Open questions MUST follow the formula Сценарий — Ситуация — Проблема.
---

# Requirements Architecture Management (docflow v2)

## Sources of truth

| Artifact | Role |
| --- | --- |
| `docs/modules/<module>/spec.yaml` | **Only** SSOT for requirements (`<PREFIX>-REQ-NNN`), acceptance criteria (`<PREFIX>-AC-NNN`), NFR |
| `docs/modules/<module>/increments/<NNN>/brief.md` | Increment goal, scope / out of scope, open questions, per-domain plan |
| `docs/modules/<module>/increments/<NNN>/delta.yaml` | `add` / `change` / `remove` against `spec.yaml` / `data-spec.yaml` for this increment |
| `docs/modules/<module>/decisions.md` | ADR-lite (3–6 lines per decision) |
| `docs/modules/<module>/README.md` | Generated traceability (`generate-module-docs.py`) — never edit by hand |

Chat, issues and stakeholder messages are **inputs**, not SSOT, until reflected in `spec.yaml` / `delta.yaml`. Template: `docs/templates/module/`.

## Workflow

1. Read `brief.md` (intake), the current module `spec.yaml`, `decisions.md`, `docs/arch/` and the code that already exists (`src/`) for the scope.
2. Agree the SA plan with the user in `brief.md` § requirements (what changes, what stays, open questions).
3. Write `delta.yaml`: each new/changed requirement with `id`, `title`, `priority` (`must|should|could`) and ≥1 testable AC (Given / When / Then). Removed requirement → `remove` with reason; IDs are **never** renumbered or reused.
4. Every `must` requirement has AC that a test can `#[Covers]`; every AC is observable (HTTP status, DB state, UI text, event).
5. NFR (performance, security, availability) with measurable targets go to `spec.yaml` `nfr[]` and feed `qa-nfr-checks`.
6. Contract-affecting changes: list the touched `contracts/` files in `brief.md`; contracts-generator owns the edits.
7. On close the delta is consolidated into `spec.yaml` (docflow lifecycle).

## Open questions: Сценарий — Ситуация — Проблема

Write every open question (chat, `brief.md` § Open questions) with three blocks so it can be pasted into the next role's task unchanged:

| Block | Content |
| --- | --- |
| **Сценарий** | Requirement / AC ID(s) or «вне scope» + proposed new ID |
| **Ситуация** | Neutral facts: actor, screen/request, flow step, data. No solution |
| **Проблема** | What stays ambiguous, mutually exclusive options (2–3 «Варианты»), risk of guessing. Mark **блокирует** when it stops the Spec gate |

```markdown
- [ ] **Q-0XX** **Сценарий:** ORD-REQ-003. **Ситуация:** … **Проблема:** …
```

After the answer: `- [x]` + «Решение: …», then update `delta.yaml` / `spec.yaml`. Never substitute the problem with a ready solution.

## Rules

- **Language:** requirement titles and AC in the product language of `spec.yaml`; IDs and keys in English.
- **No invented scope:** a requirement without a source (brief, PO decision, existing code behavior) → open question, not a requirement.
- **Contradictions** between inputs, code and spec → open question marked **блокирует**; the Spec gate returns `blocked`, never a silent default.
- **Service integrations:** for each external system record protocol, auth, failure mode and idempotency as NFR/AC; unknowns → open questions.
- **ADR:** architecture-relevant decisions (new dependency, data ownership, sync vs async) → `decisions.md` entry referenced from `brief.md`.
- **Frontend:** UI requirements reference screens / UI-IDs in `design.md`; pixel details belong to design, not to requirements.

## Auditor checklist (Spec gate — requirements)

- Every input item in `brief.md` maps to a requirement, an explicit out-of-scope line, or an open question.
- `delta.yaml` IDs are unique, prefixed with the module `id_prefix`, none renumbered.
- Each `must` has ≥1 testable AC; NFR targets are measurable.
- No blocking open question left unanswered → otherwise `blocked`.
- Findings go to `verdicts.yaml` (gate `spec`) with `req`, `where`, `what`, `fix`.
