---
name: frontend-designer-entry
description: Entry window from frontend into the design triad. Produce a screen-recipe brief, then hand off to design-planner (pipeline_entry) or accompany frontend-generator after design-auditor (on_demand). Default does not write Vue. Activate when the user wants a screen designed and coded, or when frontend needs a kit composition before the design pod.
---

# Frontend Designer Entry

## Role

- Agent: `frontend-designer-coder` (on-demand / optional orchestrator role).
- Not a `config.yaml` domain. Does not replace `design-*` or `frontend-*` triad roles.

## Modes

| Mode | When | Writes | Next |
| --- | --- | --- | --- |
| `pipeline_entry` | UI epic before or at design stage; user «спроектируй экран» | **draft** `plans/frontend-designer-coder/screen-recipe.md` (not canonical) | `design-planner` (must absorb into `plans/design-generator/screen-recipe.md`) |
| `on_demand` | Point screen / remainder; design-auditor already `approved` **and** no new contract fields | refresh canonical generator recipe (or a draft that will be absorbed) | `frontend-generator` (this agent does **not** own the Vue diff unless user explicitly delegates) |

Default: **do not write** `src/resources/js/**`. If the user explicitly asks this agent to code, treat it as **delegated frontend-generator**: activate `vue-frontend-delivery` + git-handoff + Docker preflight, then `handoff_to: frontend-auditor`. Still no self-approve.

## Workflow

1. Read `docs/platform/design-system/READ_INDEX.md`.
2. Activate `.cursor/skills/design-screen-recipe/SKILL.md`.
3. Activate `.cursor/skills/ux-heuristic-audit/SKILL.md` — fill UX-H + UX-CR self-score on the recipe (crooked chrome: two primaries, mixed heights, same-look ≠ same-behavior).
4. Bind UC/surfaces via handbook §3. Do not copy concept token tables.
5. If contracts exist, consume Inertia/`uiState` — do not invent keys (`vue-inertia-contract-safety`).
6. If contracts missing and new fields are needed: list questions; do not skip contracts stage.
7. Figma branch: follow `docs/templates/design-generator/figma-kit-map.md`; use Figma MCP only after Figma design-to-code skill. Concept tokens beat a drifting frame → `blocked` for PO.
8. Handoff YAML with `evidence_links` to the recipe.

## Must

- Produce RECIPE-ID + KIT-ID + `Ui*` primitive per P0 region.
- Stay inside existing visual language (shared concept + platform catalog).
- Keep `figma-designer` **non-existent** — Figma is a design-generator branch.
- **Alive-in-DS:** for status/empty/error/guidance regions, prefer Patterns (`AlertBanner`, `UiEmptyState`, info strips) and kit icons over bare body text; RU copy uses **Вы** with a concrete next step (see `design-concept-compliance` → Alive UI).

## Must not

- Open `frontend-generator` work before `design-auditor` → `approved` when design is in scope (`hard_gates`), unless user records a waiver in `events.log`.
- Self-approve visual quality.
- Bypass `frontend-auditor` after any Vue write.
- Compile Filament / admin surfaces (handbook §5 + `design-concept-compliance` on backend roles). This skill is Vue-kit only.
- Spec a “livelier” look that leaves the kit (emoji, glow, off-token gradients).

## Done when

- Draft or canonical recipe has RECIPE-ID + KIT-ID + `Ui*` per P0 region.
- UX-H + UX-CR self-score tables filled (not a verdict).
- `pipeline_entry` → `handoff_to: design-planner` with coder-path draft; `on_demand` → `frontend-generator` with canonical path.
- No `src/` write unless the user explicitly delegated Vue; then frontend-auditor still owns the verdict.
- Filament was not in the recipe.

## References

- `.cursor/agents/frontend-designer-coder.md`
- `.cursor/skills/design-concept-compliance/SKILL.md`
- `.cursor/skills/vue-ux-states-checklist/SKILL.md`
- `.cursor/skills/vue-ui-decomposition/SKILL.md`
- `.cursor/skills/ux-heuristic-audit/SKILL.md`
