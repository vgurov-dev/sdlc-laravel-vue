---
name: vue-a11y-patterns
description: a11y patterns for Vue/Inertia — aria-live polling, modal focus trap, form labels, keyboard.
---

# Vue A11y Patterns

## Must

- `aria-live="polite"` on import/polling status regions.
- `UiModal` — focus trap, `role="dialog"`, Escape closes.
- Form fields: visible `UiLabel` or `aria-label`.
- `aria-invalid` + error text id on invalid fields (`UiInput`).
- Icon-only buttons: `aria-label`.

## Patterns

```html
<div aria-live="polite" aria-busy="true">Импорт…</div>
```

## Auditor

Missing aria-live on async status → `rejected` for P0 flows.
