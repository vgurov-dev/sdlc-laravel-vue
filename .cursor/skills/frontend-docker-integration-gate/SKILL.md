---
name: frontend-docker-integration-gate
description: Mandatory final integration gate for Vue/Inertia frontend work in Docker Compose. Verifies build/runtime integration with backend routes and key user flows before done.
---

# Frontend Docker Integration Gate

**Prerequisite:** `.cursor/skills/docker-compose-runtime-preflight/SKILL.md` — **`compose.required_up`** from profile; node stack service Up for npm/Vite.

## When to use this skill

Use for any frontend task that changes Vue/Inertia pages, components, composables, form behavior, navigation, or API/props usage.

## Applicability formula

- **When to apply:** after frontend implementation and before final `done` status.
- **Must:** verify frontend build/lint commands in Docker, validate key UI flow against running backend, confirm no new integration runtime errors.
- **Must not:** mark task done if build fails, key route/flow is broken, or integration mismatch is unresolved.
- **Done when:** Docker-based frontend checks pass and key feature flow works against current backend.
- **If conflict:** runtime integration correctness has priority; move to `blocked` if required backend contract is missing.

## Mandatory checks (repo standard)

Run from repo root:

1. Build/lint baseline; prefer commands **inside the stack** when **`compose.node_container` is Up**:
   - `docker compose exec <compose.node_service> npm run build`
   - optional: `docker compose exec <compose.node_service> npm run lint`
   - If node is not Up, `docker compose up -d <compose.node_service>` first — see preflight skill.
2. Verify target route/flow in running stack (manual smoke):
   - open the target page (for example `/search?...`) and validate expected state transitions.
   - If the wave touches admin-managed public pages (settings, contacts, home, footer…): confirm a **filled** admin field still appears on the public page (not only in Inertia JSON). Rich-HTML fields must render as HTML (table/`<strong>`), not stripped text.

3. If integration errors appear in browser or backend response (e.g. 500):
   - capture failing request and escalate (`docker compose logs --tail=200 <compose.app_service>`).

## Acceptable / Unacceptable

- **Build and runtime**
  - Acceptable: build passes and target page flow works with actual backend responses.
  - Unacceptable: "UI compiles" but runtime request returns 500 and issue is ignored.
- **Contract usage**
  - Acceptable: UI consumes only documented props/fields and handles missing/empty states.
  - Unacceptable: hardcoded assumptions about undocumented fields or route names.
- **Completion criteria**
  - Acceptable: clear evidence of route-level smoke validation for changed page.
  - Unacceptable: `done` without opening the affected flow in running environment.

## Borderline cases to highlight

- Frontend code is correct but backend contract changed: mark blocked with explicit contract mismatch note.
- Manual flow works once but is flaky on reload/navigation: treat as unresolved integration instability.
- Build passes but only under cached environment: require reproducible command output in Docker context.
