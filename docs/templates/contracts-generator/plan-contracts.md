# Шаблон: сквозные контракты (роль `contracts-generator`)

Копируй и дроби по файлам под `docs/epic/<epic>/plans/contracts-generator/` и при необходимости дополняй `docs/epic/<epic>/plans/backend-generator/`, `docs/epic/<epic>/plans/frontend-generator/`. Все пути — **только** внутри `docs/`.

## Метаданные

| Поле | Значение |
|------|----------|
| Фича | `<feature-name>` |
| Версия контракта | |
| Дата | |

## Входы (роль `contracts-generator`)

- **Обязательный**: `docs/epic/<epic>/plans/contracts-generator/input/contract-handoff.md` при **`spec_input_status: ready`** (готовит SA: `requirements-planner`). Шаблон handoff: `docs/templates/contracts-generator/contract-handoff.md`.
- **Допустимый контекст**: `docs/epic/<epic>/REQUIREMENTS.md` (для консистентности формулировок и проверки неоднозначностей).
- **`inbox/`**, **Figma** и **`plans/design-planner/`** роль **`contracts-generator` не использует**.

## БД / домен

- Таблицы, поля, индексы, связь с legacy — отдельные файлы в `docs/epic/<epic>/plans/contracts-generator/` при необходимости.

## API / Inertia

| Маршрут / имя | Метод | Request | Response / props | Ошибки |
|---------------|-------|---------|------------------|--------|
| | | | | |

## Frontend (поверхность)

- Страницы, компоненты, props, события — деталь в `docs/epic/<epic>/plans/frontend-generator/*.md` со ссылкой сюда.

## Неоднозначности

- Список пунктов для согласования.

## Согласование

**Статус:** черновик / согласовано (дата).
