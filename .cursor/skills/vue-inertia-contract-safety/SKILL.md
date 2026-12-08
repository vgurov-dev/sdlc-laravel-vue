---
name: vue-inertia-contract-safety
description: Keep Vue/Inertia frontend aligned with approved backend contracts and requirements. Prevent invented fields, route assumptions, and silent mismatch handling.
---

# Vue Inertia Contract Safety

## When to use this skill

Use when frontend code consumes Inertia props, API responses, route names, or server-provided filters/pagination/search results.

## Applicability formula

- **When to apply:** any change touching data shape, request params, route usage, or empty/error states.
- **Must:** rely on approved requirements/spec contracts and existing backend code; handle empty/error/loading states explicitly.
- **Must not:** invent props/fields/routes or silently swallow contract mismatch.
- **Done when:** frontend data usage is traceable to contract and mismatch behavior is explicit.
- **If conflict:** approved requirements/spec artifacts have priority over assumptions.

## Rules

- Validate expected prop/data presence before usage in rendering logic.
- Keep mapping from server data to UI model explicit and readable.
- For search/filter/pagination, preserve documented parameter names and semantics.
- If backend returns unexpected shape, fail gracefully and raise integration issue.

## Acceptable / Unacceptable

- **Data fields**
  - Acceptable: use only documented fields and guard optional values.
  - Unacceptable: hardcode non-documented fields and assume they always exist.
- **Routing**
  - Acceptable: use existing named routes/patterns from project conventions.
  - Unacceptable: ad-hoc route strings guessed from UI intent.
- **Mismatch handling**
  - Acceptable: explicit fallback + visible error state + escalation note.
  - Unacceptable: `try/catch` that hides integration issue from user and logs nothing.

## Borderline cases to flag explicitly

- Contract doc outdated vs real backend behavior: mark mismatch and request source-of-truth decision.
- Temporary compatibility shim needed for rollout: allow only with explicit removal note.
- Partial data availability (feature flag or staged rollout): surface predictable UI states, avoid hidden failures.
