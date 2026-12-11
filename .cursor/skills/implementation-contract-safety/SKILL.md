---
name: implementation-contract-safety
description: Restricts implementation to approved contracts and architecture decisions without inventing fields, behavior, or trust boundaries.
---

# Implementation Contract Safety

## Triggers

Apply during backend and frontend implementation, review, refactor, or integration work that touches service, data, or Inertia page-props contracts.

## Roles

- **Implementation planner:** identifies contract surfaces, compatibility obligations, and verification points.
- **Implementation generator:** implements only approved semantics and records any contract gap as a blocker.
- **Implementation auditor:** detects drift, silent extensions, and unauthorized behavior.
- **Contracts owner:** resolves ambiguities; implementation must not guess.

## Inputs

- Approved contracts and architecture decisions.
- Approved requirements and acceptance criteria for the in-scope change.
- Project delivery, security, and contract-regression skills (`laravel-backend-delivery`, `application-security-gate`, `frontend-contract-regression`).
- Current implementation inventory and compatibility commitments.

## Core policy vs project skills

Core policy owns semantic fidelity, nullability discipline, authorization alignment, and fail-closed behavior on unknowns. Project skills (`laravel-backend-delivery`, `vue-frontend-delivery`, `ci-workflow-delivery`, …) define concrete frameworks, commands, and file locations but must not weaken contract safety.

## Outputs

- Implementation artifacts under `docs/epic/<epic>/plans/<domain>-generator/`.
- Contract trace references in code change evidence.
- Explicit gap list when approved contracts are insufficient.
- Auditor verdict and handoff with drift findings when applicable.

## Must

- Implement every exposed field, operation, error, and authorization rule exactly as contracted.
- Treat omitted, null, empty, defaulted, and unavailable values according to contract semantics.
- Route contract gaps to contracts or requirements roles instead of inventing behavior.
- Preserve backward compatibility unless an approved migration path exists.
- Keep UI-visible behavior aligned with service and data source-of-truth rules.

## Must Not

- Add fields, endpoints, events, or UI states not present in approved contracts.
- Soften authorization, validation, or error behavior for convenience.
- Convert provisional architecture assumptions into user-visible guarantees.
- Merge incompatible contract versions without an approved transition.
- Approve a handoff with known contract drift.

## Acceptance

- Every changed interface maps to an approved contract section.
- Negative and authorization paths behave as contracted.
- No undocumented public behavior was introduced.
- Residual contract questions are escalated, not hidden in code comments only.
- Auditor can reproduce conclusions from evidence links and contract references.

## Failure Protocol

Use `blocked` when contracts are missing, contradictory, or not approved for the current scope. Use `rejected` for drift, invented behavior, or incomplete negative-path coverage. Stop downstream QA sign-off until contract safety is restored or contracts are amended through the contracts triad.

## Laravel + Vue mapping

- Contract surfaces: routes + FormRequest rules, API Resources / DTOs, Inertia page props (`HandleInertiaRequests` shared props too), policy/gate abilities, validation error shapes, queue/event payloads.
- Backend: `laravel-backend-delivery`, `laravel-best-practices`, `backend-db-safety-gate`. Frontend: `vue-inertia-contract-safety`, `frontend-contract-regression`.
- Contract gaps go to `contracts-planner`/`requirements-planner`; never patch the contract inside the implementation PR.
