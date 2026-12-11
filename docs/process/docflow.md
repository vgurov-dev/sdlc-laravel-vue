# Docflow — модуль = источник правды, инкремент = временная дельта

Документ живёт, только если его читает человек или скрипт. Всё остальное — вывод CI (artifacts), а не файлы в репо.

## Структура

```
docs/modules/<module>/
  spec.yaml          # требования + AC (<PREFIX>-REQ-NNN, <PREFIX>-AC-NNN) — источник правды
  data-spec.yaml     # концепт → колонка → контракт → тесты (validate-data-spec.py; docs/process/data-spec.md)
  contracts/         # OpenAPI / JSON Schema
  design.md          # UI: экраны, UI-ID, отклонения от kit
  decisions.md       # ADR-lite, 3–6 строк на решение
  README.md          # ГЕНЕРИРУЕТСЯ: generate-module-docs.py (обзор + матрица трассируемости)
  increments/<NNN-slug>/
    brief.md         # 20–30 строк: цель, ID, план по доменам, вне скоупа
    delta.yaml       # add/change/remove к spec.yaml / data-spec.yaml
    verdicts.yaml    # вердикты 3 гейтов (validate-verdicts.py)

docs/epic/<epic>/pipeline/{state.yaml, events.log}   # состояние оркестратора (next-wave.py)
docs/arch/           # архитектура продукта (скелет: docs/templates/arch/)
docs/testops/        # стратегия тестирования, smoke-спеки
```

Шаблоны: `docs/templates/module/`. Evidence (логи тестов, скриншоты, отчёты T0) — **CI artifacts**, не коммитятся.

## Жизненный цикл инкремента

1. **Открыть:** `brief.md` + `delta.yaml` (planner; в fast-лейне planner+generator — один проход).
2. **Spec-гейт** (full): чек-листы intake…contracts по brief + delta → `verdicts.yaml`.
3. **Код:** `#[Implements('ID')]` в коде, `#[Covers('ID')]` в тестах (`app/Support/Attributes`).
4. **Code-гейт:** `git diff` + вывод T0 → `verdicts.yaml`.
5. **Acceptance-гейт** на dev-стенде (+ visual-qa для UI) → `verdicts.yaml`.
6. **Release:** `validate-verdicts.py --release-ready` (скрипт, без LLM). Деплой — только dev/stand.
7. **Закрыть:** дельту слить в `spec.yaml` / `data-spec.yaml`, перегенерировать README, `brief.md` / `delta.yaml` удалить (история в git), `verdicts.yaml` оставить.

## Трассируемость без ручных матриц

`generate-module-docs.py` сканирует `#[Implements]` / `#[Covers]` и строит таблицу REQ → реализация → тесты → статус. CI: `--check` (README актуален, нет ссылок на несуществующие ID), `--strict` — каждый `must` реализован и покрыт.

## Правила

- Входящий запрос (чат, issue) — не SSOT: фиксируется в `spec.yaml` / `brief.md` до планирования.
- ID требований не перенумеровываются; удалённое требование — `status: removed` в дельте.
- Один инкремент = одна ветка `feat/**` = один PR в `dev`.
- Эпики старого формата (`docs/epic/<epic>/plans/…`, `audit-notes.md`) проверяются legacy-валидаторами до закрытия; новые фичи — только этот формат.

См. `docs/process/audit-gates.md`, `docs/process/pipeline.md`, `docs/process/model-routing.md`.
