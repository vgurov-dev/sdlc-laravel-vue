---
name: architecture-threat-boundaries
description: Defines trust boundaries, data classification, and threat constraints before architecture options are selected.
---

# Architecture Threat Boundaries

## Triggers

Apply when architecture work starts, sensitive data is introduced, trust boundaries change, a new integration or dependency is proposed, or a security non-functional requirement affects design choices.

## Roles

- **Architecture planner:** inventories assets, actors, trust zones, and disqualifying security constraints for option evaluation.
- **Architecture generator:** documents boundaries, data flows, threat classes, and security-driven rejections in the architecture artifact.
- **Architecture auditor:** verifies that every viable option respects mandatory boundaries and that rejected options cite concrete violations.
- **Security owner:** approves residual risk and exceptions outside mandatory controls.

## Inputs

- Approved requirements, including security and privacy non-functional requirements.
- Existing system boundary and dependency inventory.
- Project profile constraints for auth, runtime isolation, and deployment topology.
- Known compliance, retention, residency, or audit obligations.

## Core policy vs project skills

Core policy owns boundary definition, data classification, threat reasoning, and option disqualification. Project security skills (`application-security-gate`) implement concrete controls later; they do not replace boundary analysis or authorize unsafe architecture choices.

## Outputs

- Trust-zone map with actors, entry points, and allowed data movement.
- Data-classification table covering sensitivity, retention, residency, and logging constraints.
- Threat-class checklist with mitigations or explicit residual risk.
- Security disqualifiers that remove options before final selection.
- References in `docs/epic/<epic>/plans/architecture-generator/architecture.md`.
- Product-level copy after approval: `docs/arch/threat-boundaries.md` (skeleton `docs/templates/arch/threat-boundaries.md`).

## Must

- Classify data before selecting storage, transport, or front-end exposure patterns (Inertia shared/page props are visible to the browser).
- Identify authentication, authorization, and session boundaries for every external entry point.
- Evaluate spoofing, tampering, repudiation, information disclosure, denial of service, and privilege escalation where relevant.
- Reject options that violate mandatory security requirements without an approved exception.
- State where secrets, credentials, and personal data may and may not appear.
- Trace every security constraint to a requirement, policy, or explicit owner decision.

## Must Not

- Treat security tooling selection as a substitute for boundary analysis.
- Approve browser-side storage (localStorage, Inertia props, Vite env) or logging of secrets unless explicitly authorized.
- Ignore known critical dependency or supply-chain risk without mitigation and owner visibility.
- Defer mandatory controls to implementation without recording them as architecture blockers.
- Hide a rejected option's security failure behind vague complexity language.

## Acceptance

- Every external interface has defined trust and authorization expectations.
- Sensitive data paths are explicit, including backups, logs, queues, and analytics.
- Disqualified options cite the violated boundary or requirement.
- Residual risks have owners and downstream verification expectations.
- Contracts and implementation roles receive no unresolved security unknowns.

## Failure Protocol

Use `blocked` when security authority, classification rules, or threat scope are undefined. Use `rejected` when an option set ignores mandatory boundaries or omits required analysis. Escalate exceptions to the security owner; architecture must not self-approve a boundary waiver.

## Laravel + Vue mapping

- Trust zones to name explicitly: browser (Vue/Inertia) → web/API routes → application services → DB/Redis/queue → third-party APIs; admin panel (e.g. Filament) as a separate, higher-privilege zone.
- Check: what is serialized into Inertia props / API Resources (data minimization), `VITE_*` variables (public by definition), session/Sanctum/Fortify boundaries, policies/gates per entry point, upload/import entry points, queue payloads containing PII, log/backup retention.
- Concrete controls are verified later by `application-security-gate` (OWASP-style SEC-* checks).
