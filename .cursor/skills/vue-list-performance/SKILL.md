---
name: vue-list-performance
description: Virtualization and list performance for long search/import result sets.
---

# Vue List Performance

## When to apply

Lists &gt; 50 rows (search results, import logs, admin tables in Vue).

## Must

- Paginate server-side when contract supports it.
- Consider virtual scroll (`@tanstack/vue-virtual` or equivalent) only after PO approval for new deps.
- Avoid heavy computed per row in template — map in script/composable.

## Borderline

- &lt; 50 rows: simple list OK.
- 50–200: pagination required.
- &gt; 200: virtualize or server page.

## Document in frontend-plan

Expected row counts and chosen strategy.
