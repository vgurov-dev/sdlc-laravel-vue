# Шаблон: план no-figma design (роль `design-planner`)

Используй как основу для `docs/epic/<epic>/plans/design-planner/design-plan-no-figma.md`.

Start: `docs/platform/design-system/READ_INDEX.md`.

Skill: `.cursor/skills/design-system-delivery/SKILL.md` + `.cursor/skills/design-screen-recipe/SKILL.md`.

## Метаданные

| Поле | Значение |
|------|----------|
| Epic | `<epic>` |
| Branch | `no-figma` |
| Lane | |
| Дата | |

## Входы (обязательно)

- `docs/epic/<epic>/REQUIREMENTS.md`
- `docs/epic/<epic>/traceability/use-cases.md` — все `UC-<EPIC>-*`
- `docs/platform/design-system/READ_INDEX.md`
- `docs/platform/design-system/recipes/README.md`
- `docs/platform/design-system/concept/design-concept.md`
- `docs/platform/design-system/concept/design-concept-formation-guide.md` — процесс, шаблоны §
- `docs/platform/design-system/concept/design-concept-handbook.md`

## Non-goals

- Поверхности других эпиков, cart/card/checkout если не в scope
- Новые routes/props (contracts domain)

## Планируемые артефакты

| Артефакт | Путь | Содержание |
|----------|------|------------|
| Design spec | `plans/design-generator/design-spec-no-figma.md` | Regions, states, tokens, responsive, interactions |
| Screen recipe | `plans/design-generator/screen-recipe.md` | RECIPE-ID, KIT-ID, `Ui*` per P0 region |

## Трассировка UC → surface

| UC-ID | Route / surface | Concept § | DC-* | P0/P1 |
|-------|-----------------|-----------|------|-------|
| | | | | |

## Screen recipe (P0)

Copy table from `docs/templates/design-generator/screen-recipe.md`. Citation budget: RECIPE-ID + KIT-ID + one handbook §3 concept §. No token-table paste.

## States checklist (P0)

Для каждого интерактивного региона: `initial`, `loading`, `empty`, `error`, `success` (и `partial` если нужно).

## Responsive checklist

| Surface | Mobile rule | Tablet | Desktop |
|---------|-------------|--------|---------|
| | | | |

## Interaction notes

| Surface | Focus/keyboard | Transitions | Disabled rules |
|---------|----------------|-------------|----------------|
| | | | |

## Auditor reject criteria

1. P0 UC без region в spec
2. P0 без empty/loading/error states
3. P0 без RECIPE-ID / Vue primitive в `screen-recipe.md`
4. Нет ссылки на concept § / DC-* **в пределах citation budget** (recipe + kit + one §)
5. Drift vs REQUIREMENTS без PO note
6. Изобретённые props/routes
7. Branch не `no-figma` без Figma plan

## Согласование

**Статус:** черновик / согласовано (дата).
