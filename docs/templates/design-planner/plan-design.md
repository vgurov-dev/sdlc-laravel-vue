# Шаблон: план работы с Figma (роль `design-planner`)

Используй как основу для `docs/epic/<epic>/plans/design-planner/figma-design-plan.md`.

Skill: `.cursor/skills/design-system-delivery/SKILL.md` + `.cursor/skills/design-screen-recipe/SKILL.md`.

Required with this plan: `docs/epic/<epic>/plans/design-generator/figma-kit-map.md` (node-id → KIT-ID → Vue). Platform index: `docs/platform/design-system/figma-kit-map.md`.

## Метаданные

| Поле | Значение |
|------|----------|
| Фича | `<feature-name>` |
| Платформа макетов | desktop (по умолчанию) |
| Дата | |

## Ссылки на Figma

| Артефакт | URL | node-id (если есть) |
|----------|-----|---------------------|
| Файл | | |
| Ключевые фреймы | | |

## Политика одного файла (Single File Policy)

- Работа ведётся в **одном проектном Figma-файле** для фичи/продукта.
- Новые итерации и альтернативы добавляются как **дополнительные страницы (Pages)** в этом же файле.
- `v1`, `v2` и последующие версии оформляются как **разные страницы** внутри того же файла.
- Новый Figma-файл создаётся только по явному согласованию.

| Поле | Значение |
|------|----------|
| Primary Figma file URL | |
| File key | |
| Reuse existing file confirmed (yes/no) | |
| Если создан новый файл: причина + ссылка на согласование | |

## Входы (только из `docs/`)

- **Обязательно — use cases:** `docs/epic/<epic>/traceability/use-cases.md` — все `UC-<EPIC>-*` (основной и альтернативные потоки, `screen:*` meta).
- `docs/epic/<epic>/REQUIREMENTS.md` (индекс UC, scope)
- При необходимости `docs/epic/<epic>/plans/requirements-planner/sa-<feature-name>.md` (индекс UC)
- При необходимости `docs/epic/<epic>/plans/frontend-generator/*.md`

## Что сделано в Figma

- Список экранов/состояний и соответствие требованиям.
- Список созданных/обновлённых страниц (включая `v1`/`v2`, если применимо).

## Трассировка к use cases

| UC-ID | Фрейм / экран в Figma (имя, node-id) | screen meta | Примечание |
|-------|--------------------------------------|-------------|------------|
| UC-CAT-001 | | screen:filters | |

## Отклонения от REQUIREMENTS

- Если макет уточняет или меняет поведение — зафиксировать; критичные изменения → append-only вопрос в `REQUIREMENTS.md`.

## Согласование

**Статус:** черновик / согласовано (дата).

До согласования не передавать дальше по пайплайну как финальный визуальный контракт; следующий шаг — **requirements-generator** (обновить `contract-handoff.md` после design), не прямой вызов `contracts-generator`.
