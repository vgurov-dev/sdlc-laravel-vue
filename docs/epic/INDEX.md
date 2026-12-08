# Индекс эпиков

Реестр эпиков проекта. Правила именования и структура каталогов — [README.md](./README.md).

**Source of truth для статуса:** `docs/epic/<epic>/pipeline/state.yaml` (`status`, `current_stage`).

## Платформа

| Эпик | Статус | `current_stage` | Описание |
| --- | --- | --- | --- |
| `platform-bootstrap` | **planned** | `none` | Process kit → архитектура → локальный стек → скелет приложения → QA bootstrap (lane `bootstrap`; чеклист «первые 5 PR» — [`process-kit-manifest.md`](../process/process-kit-manifest.md)) |

## Продукт

| Эпик | Статус | `current_stage` | Описание | Зависимости |
| --- | --- | --- | --- | --- |
| _добавляйте строки по мере появления эпиков_ | | | | |

## Общие артефакты

| Путь | Назначение |
| --- | --- |
| `shared/` | Общие спеки (validation, ux-ui design concept и т. п.) — создайте при необходимости |
| `archive/` | История снимков traceability (read-only) |
