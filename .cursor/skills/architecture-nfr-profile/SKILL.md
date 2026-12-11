---
name: architecture-nfr-profile
description: Defines measurable non-functional targets, capacity assumptions, and verification expectations for downstream QA and runtime roles.
---

# Architecture NFR Profile

## Triggers

Apply when architecture decisions affect performance, latency, concurrency, availability, reliability, resilience, operability, or cost envelopes.

## Roles

- **Architecture planner:** defines which non-functional dimensions matter, what evidence is needed, and which requirements must be measurable before approval.
- **Architecture generator:** authors capacity and non-functional profiles with explicit assumptions, targets, and scaling triggers.
- **Architecture auditor:** verifies measurability, traceability, and feasibility without converting design targets into product guarantees.
- **QA triad:** verifies implementation against approved targets using `qa-nfr-checks` and project executors (`qa-executor-phpunit`, `qa-e2e-browser-tests`).
- **Runtime and release roles:** collect operational evidence against the approved profile.

## Inputs

- Approved functional and non-functional requirements.
- Project profile capacity dimensions and operating ranges.
- Runtime, deployment, and cost constraints from the project profile.
- Architecture decision options and rejected alternatives.

## Core policy vs project skills

Core policy owns target definition, assumption disclosure, operating-range semantics, and downstream handoff. Project execution skills (e.g. `qa-executor-phpunit`, `docker-compose-runtime-preflight`) run measurements later; they must not invent thresholds or redefine approved targets.

## Outputs

- Non-functional profile in `docs/epic/<epic>/plans/architecture-generator/architecture.md`.
- Product-level profile after approval: `docs/arch/nfr-profile.md` (skeleton `docs/templates/arch/nfr-profile.md`).
- Capacity assumptions per profile-defined dimension: baseline, expected, and stress points.
- Measurable targets or explicitly provisional targets pending owner approval.
- Scaling signals, bottlenecks, failure behavior, and mitigation strategies.
- Verification expectations for QA, runtime, and release roles.

## Must

- Use profile-defined capacity dimensions instead of fixed traffic tiers.
- Distinguish product guarantees from engineering assumptions and monitoring targets.
- Cover latency, throughput, concurrency, availability, recovery, and operability where applicable.
- Identify saturation points, queueing behavior, and dependency failure modes.
- Link each target to a requirement identifier or documented owner decision.
- State the evidence QA and runtime must produce before release.

## Must Not

- Present unapproved assumptions as contractual service levels.
- Leave critical non-functional requirements without a measurable or explicitly deferred target.
- Shift target ownership to QA or runtime without documenting the approved profile.
- Optimize for a single happy-path metric while ignoring tail latency or recovery behavior.
- Approve an option whose operating range is unsupported by stated constraints.

## Acceptance

- Applicable non-functional requirements have targets, deferrals, or explicit blockers.
- Capacity reasoning exposes bottlenecks and scaling triggers.
- Downstream roles can derive checks without inventing thresholds.
- Auditor can distinguish approved guarantees from design assumptions.
- Residual non-functional risk is visible before contracts and implementation.

## Failure Protocol

Use `blocked` when workload shape, environment constraints, or owner-approved thresholds are missing. Use `rejected` when targets are unmeasurable, untraceable, or contradict requirements. Record deferred dimensions with the decision needed to unblock them.

## Laravel + Vue mapping

- Typical dimensions: p95/p99 latency of Inertia page loads and JSON endpoints, queue throughput and lag (Horizon/Redis), DB query budget per request (N+1 limits), PHP-FPM/Octane worker concurrency, cache hit ratio, import/export job duration, front-end bundle size / LCP budget.
- Save targets in `architecture.md`; hardware/capacity elicitation rules are in `.cursor/rules/architecture-load-and-capacity.mdc`.
- QA verifies via `qa-nfr-checks`; runtime evidence via `runtime-evidence-pack`.
