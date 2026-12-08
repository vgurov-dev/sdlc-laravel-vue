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

Это же — вход `ui-probes.routes.json` (маршрут × состояние × вьюпорты 390/768/1280/1440).

| Route/region | UI-ID | initial | loading | empty | error | partial | long text | State URL / fixture |
|--------------|-------|---------|---------|-------|-------|---------|-----------|---------------------|
| | | | | | | | | |

## Component architecture

Bind to `screen-recipe.md`. New controls = `Components/UI/*`.

| Component | RECIPE-ID | Responsibility | Props/emits |
|-----------|-----------|----------------|-------------|
| | | | |

## Skills to apply

- `vue-component-architecture`, `tailwindcss-development`
- `vue-inertia-contract-safety`, `ui-states`
- `design-spec` (recipe rows, `data-ui`), `ui-probes` (static lint + live probes)

## Verification plan

| Check | Command / action |
|-------|------------------|
| Build | `docker compose exec node npm run build` |
| Smoke routes | list URLs + states to verify |
| Lint (optional) | `docker compose exec node npm run lint` |
| UI static lint | `python3 scripts/ci/ui-static-lint.py --changed origin/dev` |
| UI probes | `cd src/tests/ui-probes && APP_URL=… npx playwright test` → `test-results/ui-probes-report.json` |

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
