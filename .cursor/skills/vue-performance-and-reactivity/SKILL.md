---
name: vue-performance-and-reactivity
description: Apply Vue 3 reactivity and rendering performance guardrails for production UI. Focus on predictable watchers, efficient computed usage, and stable rendering under user interactions.
---

# Vue Performance and Reactivity

## When to use this skill

Use when implementing reactive state, watchers, search/filter interactions, lists, or expensive UI updates.

## Applicability formula

- **When to apply:** any change in `ref/reactive/computed/watch/watchEffect`, list rendering, or frequent user-triggered updates.
- **Must:** choose the simplest reactive primitive, keep watchers intentional, and avoid unnecessary recomputation/rerender.
- **Must not:** use watchers as hidden business-flow orchestrators or trigger expensive operations on every keystroke without control.
- **Done when:** reactive behavior is deterministic and interaction-heavy flows remain responsive.
- **If conflict:** correctness first, then optimize with minimal complexity.

## Rules

- Prefer `computed` for pure derivations; use `watch` for side effects only.
- Debounce/throttle network-heavy search or filter calls when required by UX.
- Ensure stable keys for dynamic lists and avoid reactive over-wrapping large static data.
- Avoid deep watchers unless truly necessary; document why if used.

## Acceptable / Unacceptable

- **Watch usage**
  - Acceptable: watch specific source and trigger explicit side effect.
  - Unacceptable: broad deep watch that triggers multiple unrelated actions.
- **Search behavior**
  - Acceptable: debounced request flow with loading and stale-response handling.
  - Unacceptable: request per keystroke with race-condition-prone updates.
- **Computed**
  - Acceptable: cached derived state from reactive inputs.
  - Unacceptable: heavy imperative logic inside template expressions.

## Borderline cases to flag explicitly

- UX demands immediate search while backend is slow: document tradeoff and mitigation.
- Performance fix introduces complexity: keep simplest solution that meets response expectations.
- Reactive bug only appears on rapid input: note reproducible steps and race-handling approach.

## Long lists (merged from `vue-list-performance`)

| Rows | Strategy |
| --- | --- |
| < 50 | plain list |
| 50–200 | server-side pagination (when the contract supports it) |
| > 200 | server pages or virtual scroll (`@tanstack/vue-virtual`; new dependency needs PO approval) |

Map per-row data in script/composable, not in the template. Record expected row counts and the chosen strategy in `frontend-plan.md`.
