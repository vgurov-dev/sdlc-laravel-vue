---
spec_input_status: blocked
---

# Запрос на контракты (handoff → `contracts-generator`)

Роль **`requirements-planner`** создаёт и ведёт этот файл. Для рольа **`contracts-generator`** этот документ — **обязательный продуктовый ввод**; дополнительно он может читать `REQUIREMENTS.md` как контекст. Figma не открывает.

При заполнении сводки UI и границ backend↔frontend SA опирается на **`docs/epic/<epic>/traceability/use-cases.md`** и индекс в `REQUIREMENTS.md`.

**Путь:** `docs/epic/<epic>/plans/contracts-generator/input/contract-handoff.md`

## Статус `spec_input_status`

| Значение   | Смысл |
| ---------- | ----- |
| `blocked`  | Запуск `contracts-generator` **запрещён**: файл пустой, незаполнен или handoff не готов. |
| `draft`    | Черновик для правок SA; `contracts-generator` **не запускать**, пока не будет `ready`. |
| `ready`    | Достаточно данных для контрактов; можно вызывать `contracts-generator`. |

## Сводка UI для контрактов (без Figma у contracts-generator)

- Экраны / состояния, какие данные показываются, действия пользователя → что нужно от API / Inertia.

## Данные, домен, таблицы

- Какие сущности / таблицы / индексы (намерение), связи, legacy.

## Backend ↔ frontend

- Маршруты, Inertia props, JSON API, очереди / события — намерение и границы.

## Трассировка к дизайну (для людей и SA)

- Ссылка на `docs/epic/<epic>/plans/design-planner/figma-design-plan.md`, node-id кадров при необходимости.

## Открытые вопросы для spec

- Что должен явно зафиксировать или вынести на согласование `contracts-generator`.

## Готовность

- Переведи в YAML `spec_input_status: ready` **только** после согласования с пользователем содержания handoff (отдельно от согласования финальных контрактов).
