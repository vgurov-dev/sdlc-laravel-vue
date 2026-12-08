# Figma ↔ kit map — `<epic>`

Template: `docs/templates/design-generator/figma-kit-map.md`

**Required** when design branch is `figma`. **n/a** on `no-figma` unless a frame already exists.

Platform index: `docs/platform/design-system/figma-kit-map.md`  
Skill: `.cursor/skills/design-screen-recipe/SKILL.md`

| Field | Value |
| --- | --- |
| Epic | `<epic>` |
| Figma file URL | |
| File key | |

## Map

| Figma node-id | Frame name | KIT-ID | Vue | RECIPE-ID | Status |
| --- | --- | --- | --- | --- | --- |
| | | | `UiButton` … | | `synced` \| `drift` \| `missing` |

## Drift

If a frame contradicts shared/platform tokens (e.g. violet primary): **do not implement the frame**. Record `drift`, escalate PO. Concept wins on visual tokens.

## Code Connect

Optional platform follow-up (`.figma.ts` next to `Components/UI/*`). Not a per-epic blocker. Track here as `n/a` or ticket.

## Auditor reject (figma branch)

- Empty map while P0 UC have frames
- node-id missing for a P0 UC listed in the Figma plan
- `synced` claimed while KIT-ID / Vue primitive blank
