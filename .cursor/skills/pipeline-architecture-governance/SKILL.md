---
name: pipeline-architecture-governance
description: Governs lane-aware, stateful, observable orchestration and deterministic pipeline transitions; use when orchestrating, refactoring or auditing the feature pipeline and agent handoffs.
---

# Pipeline Architecture Governance

Use this skill when orchestrating, refactoring, or auditing the feature pipeline and agent handoffs.

## Purpose

Keep pipeline execution scalable, observable, and low-friction by enforcing:

- lane-based execution (`fast|standard|critical`),
- stateful orchestration (`state.yaml`),
- append-only transition telemetry (`events.log`),
- deterministic handoff checks,
- GitHub **control plane** duties in `pipeline.md` (chunked `orchestrator` queue, **PO eye**, QA reporting) — not a second pipeline.

## Mandatory Inputs

Read before action:

1. `docs/process/config.yaml`
2. `docs/process/pipeline.md`
3. `docs/modules/<module>/increments/<NNN>/pipeline/state.yaml` (if exists)
4. `docs/modules/<module>/increments/<NNN>/pipeline/events.log` (if exists)

## Orchestration Checklist

1. Confirm increment `<module>/<NNN-slug>` (folder `docs/modules/<module>/increments/<NNN-slug>/`).
2. Confirm or select lane (`standard` default).
3. Ensure pipeline files exist:
   - `docs/modules/<module>/increments/<NNN>/pipeline/state.yaml`
   - `docs/modules/<module>/increments/<NNN>/pipeline/events.log`
4. Write `stage_enter` event.
5. Execute **one dispatch wave** at a time (see `pipeline.md` → Dispatch waves). Within **order 7**, backend and frontend may share a wave when `parallel_with` applies. QA is **order 8**.
6. Validate handoff:
   - `input_complete=true|false`
   - `output_complete=true|false`
7. If any false, set `blocked` and write `handoff_rejected`.
8. Respect `hard_gates` and lane `required`/`optional` from `config.yaml` (auditor verdicts are mandatory on all lanes).
9. **UI scope on fast lane:** if PR/epic touches `src/resources/js/**` or traceability UI P0 rows, set `scope_overrides.design: required` and run design triad before contracts/frontend.
10. **Optional roles:** never treat `skill-factory` as a wave. Dispatch `visual-qa-reviewer` after frontend-auditor on UI; **required** on `standard`/`critical`.
11. On completion, ensure `verdicts.yaml` (release) and set `done` only after **PO eye** (user-visible admin/public UI) and with no open blockers from that review. Do not close GitHub issues without explicit PO yes.
12. **GitHub queue:** work issues labeled `orchestrator` in **chunks**. Daily report on orchestrator-labeled **feature PRs** only. In Progress = comment on the issue (no Status field).
13. **QA reporting:** triad reports to orchestrator. PO-found defects → QA then Dev. Waivers (frontend skip / Filament skip / SM-not-blocking) need explicit PO ok to leave increment DoD.

## Handoff Validation Rules

For every transition `A -> B`, validate:

- Required artifacts from `A` exist at canonical paths.
- Artifacts are non-empty and structurally usable.
- `B` prerequisites from pipeline definition are satisfied.
- For transitions into or out of **backend**, **frontend**, or **qa** verification: do not advance on chat-only claims if runtime-dependent work is in scope — orchestrator should expect **Docker Compose preflight** evidence per `.cursor/skills/docker-compose-runtime-preflight/SKILL.md` (or explicit `blocked` / waiver in `events.log`).

If validation fails:

- update `state.yaml` with `status: blocked`,
- set `blocking_reason` with actionable fix,
- append event with concrete missing element.

## Lane Escalation Rules

Escalate lane automatically when new risk appears:

- DB schema/index impact -> at least `standard`; if high risk, `critical`
- Auth/security/payment/core infra impact -> `critical`
- Cross-layer uncertainty unresolved after spec stage -> `critical`

Write explicit `lane_escalated` event with reason.

## Anti-Patterns (Do Not)

- Do not progress stages without state/event update.
- Do not skip `hard_gates` on any lane (including `fast`).
- Do not rely on chat-only status.
- Do not treat downstream artifacts as optional if pipeline marks them required for the active lane.
- Do not dump the whole GitHub `orchestrator` queue in one wave.
- Do not merge while **PO eye** or its review blockers remain.
- Do not treat GAP-UI screenshots as a substitute for approved Playwright SM when those rows are in `qa_plan`.

## Output Contract

At any checkpoint, orchestrator response must include:

- `epic`
- `lane`
- `status`
- `current_stage`
- `next_stage`
- `blocking_reason` (or `null`)
- last 1-3 key events summary
