---
name: requirements-discovery-pack
description: Collects execution-relevant context, constraints, integrations, and assumptions before architecture to reduce downstream regeneration.
---

# Requirements Discovery Pack

## Triggers

Apply during intake and requirements work, before architecture approval, whenever integrations, constraints, or operating assumptions are unclear.

## Roles

- **Requirements planner:** defines discovery scope, source inventory, and completeness criteria.
- **Requirements generator:** authors the discovery pack and links it to use cases.
- **Requirements auditor:** rejects architecture handoff when execution-relevant context is incomplete.
- **Decision owner:** resolves blocking assumptions and approves the discovery baseline.

## Inputs

- Source material under `docs/modules/<module>/increments/<NNN>/brief.md`.
- Existing project profile, including runtime, environments, and declared integrations.
- Approved or draft use cases and global constraints.
- Prior architecture, platform, or compliance decisions when reusing a project.

## Core policy vs project skills

Core policy owns discovery completeness, provenance, and traceability. Project skills may add domain-specific discovery prompts or checklists but must not invent integrations, constraints, or authority.

## Outputs

- `docs/modules/<module>/increments/<NNN>/brief.md`.
- Planner artifacts under `docs/modules/<module>/increments/<NNN>/brief.md`.
- Traceability from context items to `UC-*`, `FR-*`, `NFR-*`, or explicit deferrals.
- Discovery completeness statement in the requirements auditor handoff.

## Required brief.md § context sections

1. **Sources** — authoritative inputs and their freshness.
2. **External systems** — APIs, data sources, identity providers, payment, messaging, analytics.
3. **Constraints** — legal, security, infra, budget, timeline, compatibility, residency.
4. **Assumptions** — each with owner, review trigger, and impact if wrong.
5. **Out of scope** — explicit non-goals for this epic.
6. **Environment expectations** — local, staging, production separation needs at a product level.
7. **Open decisions** — blocking vs non-blocking, using the UC / Situation / Problem formula.

## Must

- Capture every material integration and hard constraint before architecture.
- Separate observed facts from proposed interpretations.
- Mark blocking unknowns explicitly.
- Align environment expectations with the project profile or record a profile patch request for workflow.
- Keep identifiers stable when updating the pack.

## Must Not

- Start architecture while blocking discovery items remain unresolved.
- Treat missing integration inventory as “to be decided in implementation”.
- Hide assumptions inside free-form requirement prose without the assumptions register.
- Rewrite source statements without provenance.
- Approve a pack that omits security, data, or compliance constraints present in source material.

## Acceptance

- Every external dependency has an owner, interface class, and disposition.
- Blocking assumptions are resolved or explicitly accepted by the decision owner.
- Requirements auditor can trace each architecture-driving fact to brief.md § context or spec.yaml.
- Downstream workflow specialization is unlikely to require immediate profile rediscovery.
- `brief.md` § context is non-empty and structurally complete.

## Failure Protocol

Use `blocked` for missing source authority or unresolved blocking decisions. Use `rejected` for incomplete discovery, untraceable assumptions, or omitted integrations. Record the minimum additions needed and stop architecture dispatch until the pack is repaired.

## Template

`docs/templates/module/spec.yaml` (the discovery baseline goes into the module `spec.yaml` / increment `brief.md`). Pair with `requirements-architecture-management` (UC/BR/FR/NFR) — brief.md § context is the discovery baseline, requirements are the normative output.
