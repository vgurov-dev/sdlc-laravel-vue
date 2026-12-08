# Эпики

Каталог эпиков проекта (платформенных и продуктовых). Процесс доставки: [`docs/process/`](../process/README.md).

## Реестр

Полный список эпиков и статусы — в [INDEX.md](./INDEX.md).

## Структура каталога эпика

```
docs/epic/<epic>/
├── inbox/              # сырые входы (ТЗ, CSV, заметки) — опционально
├── pipeline/
│   ├── state.yaml      # текущий статус пайплайна
│   └── events.log      # append-only аудит переходов
├── REQUIREMENTS.md     # UC/FR/NFR/AC рамка + ссылки на traceability/
├── traceability/       # FR catalog, UC, BR, матрица (активная версия)
│   ├── normative-fr-catalog.md
│   ├── use-cases.md
│   ├── business-rules.md
│   ├── nfr-matrix.md
│   ├── traceability-matrix.yaml
│   ├── waiver-registry.md
│   └── CHANGELOG.md
├── plans/
│   └── <domain>-<role>/   # артефакты triad-ролей (planner/generator/auditor)
└── REPORT.md           # итоговый отчёт (при закрытии)
```

Общие спецификации — в `shared/` (создайте при необходимости).  
Суперседед артефакты — в `archive/` (не в активном каталоге эпика).

## Именование

| Правило | Пример |
| --- | --- |
| English **kebab-case** | `order-checkout`, `data-import` |
| Имя отражает **домен**, не URL и не имя прототипа | `order-checkout`, не `checkout-page` |
| Платформенный/bootstrap-эпик | `platform-bootstrap` (lane `bootstrap`, см. `docs/process/config.yaml`) |
| Git-ветка реализации | `feature/<epic>` (или `feature/<epic>-<suffix>` для cloud-агентов) — по ней `pr-report-comments.yml` находит эпик |

## Типы эпиков

- **Платформенный** — архитектура, контракты платформы, индекс NFR и декомпозиция (опциональный parent-эпик: его `REQUIREMENTS.md` — очередь остатка scope, см. `requirements-architecture-management`).
- **Реализации** — отдельный продуктовый инкремент с собственным пайплайном intake → release.

Декомпозиция уточняется на этапе **contracts**; новые эпики добавляют строку в `INDEX.md` и каталог по шаблону выше.

## Статусы в INDEX

**Реестр:** [INDEX.md](./INDEX.md) отражает `pipeline/state.yaml` каждого эпика. При расхождении править INDEX после обновления `state.yaml` (или наоборот — в одном коммите).

| Статус | Значение |
| --- | --- |
| `planned` | Зарезервировано имя и scope; пайплайн не запущен (`current_stage: none`) |
| `executing` / `verification` / `awaiting_approval` | Активная стадия (см. `current_stage` в `state.yaml`) |
| `blocked` | Остановлен: `blocking_reason` в `state.yaml`; re-audit или product gate |
| `done` | Закрыт `REPORT.md` и release-auditor → `verdict=approved`. Живой SSOT остаётся; remainder инкрементов → archive (**close-and-compact**, `pipeline.md`) |
| `archived` | Схлопнут в owner-эпик; каталог в `docs/epic/archive/`; CI не валидирует |
| `failed` | Терминальный сбой; recovery в `blocking_reason` / audit-notes |

Допустимые значения — только из [pipeline.md](../process/pipeline.md) § Status enum.

## Что проверяет CI

`validate-pipeline-auditors.py` (job `pipeline-auditors` в `ci.yml`) падает на неизвестных статусах, отсутствии `events.log` при активном эпике и расхождении log ↔ audit-notes. `docs/epic/shared/` и `docs/epic/archive/` — **не эпики**, в CI scope не входят.

## Связанные документы

- [docs/process/](../process/README.md) — pipeline, `config.yaml`, auditors, rules
- `docs/arch/ARCHITECTURE_VISION.md` — целевая архитектура (создаётся в эпике `architecture`)
