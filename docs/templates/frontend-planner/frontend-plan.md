# Шаблон: план frontend (роль `frontend-planner`)

Используй как основу для `docs/epic/<epic>/plans/frontend-planner/frontend-plan.md`.

Skill: `.cursor/skills/vue-frontend-delivery/SKILL.md`.

## Метаданные

| Поле | Значение |
|------|----------|
| Epic | `<epic>` |
| Feature | `<feature-name>` |
| Ветка Git | `feature/<feature-name>-<suffix>` |
| Дата | |

## Mandatory inputs (stop if missing)

- [ ] `REQUIREMENTS.md`
- [ ] `plans/design-generator/design-spec-no-figma.md` (или approved Figma plan + spec)
- [ ] `plans/design-generator/screen-recipe.md`
- [ ] `plans/contracts-generator/` (Inertia props, `uiState`)
- [ ] `docs/platform/design-system/READ_INDEX.md` then handbook §3 **one** § + RECIPE-ID
- [ ] `plans/qa-planner/` (если qa_plan approved)

## Surface map

| Route | Design regions | RECIPE-ID | KIT-ID | Contract doc | Concept § | DC-* |
|-------|----------------|-----------|--------|--------------|-----------|-------|
| | | | | | | |

## UX states to implement

| Route/region | initial | loading | empty | error | partial |
|--------------|---------|---------|-------|-------|---------|
| | | | | | |

## Component architecture

Bind to `screen-recipe.md`. New controls = `Components/UI/*`.

| Component | RECIPE-ID | Responsibility | Props/emits |
|-----------|-----------|----------------|-------------|
| | | | |

## Skills to apply

- `vue-component-architecture`, `tailwindcss-development`
- `vue-inertia-contract-safety`, `frontend-contract-regression`
- `design-concept-compliance`, `design-screen-recipe`, `design-live-consistency`

## Verification plan

| Check | Command / action |
|-------|------------------|
| Build | `docker compose exec node npm run build` |
| Smoke routes | list URLs + states to verify |
| Lint (optional) | `docker compose exec node npm run lint` |

## Planned file changes

| File | Action | Summary |
|------|--------|---------|
| | | |

## Risks / open questions

| ID | Risk | Mitigation |
|----|------|------------|
| | | |

## Согласование плана

**Статус:** не согласован / согласован (дата).

Код не пишется до согласования этой версии плана.
