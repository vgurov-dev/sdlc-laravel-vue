# Docflow v2 — модуль = источник правды, инкремент = временная дельта

Цель: перестать генерировать прозу, которая дублирует код и устаревает. Документ живёт, только если его
читает человек или скрипт. Всё остальное — вывод CI (артефакты), а не файлы в репо.

## Структура

```
docs/modules/<module>/
  spec.yaml          # требования + AC (ID: <PREFIX>-REQ-NNN, <PREFIX>-AC-NNN) — источник правды
  data-spec.yaml     # данные: концепт → колонка → контракт → тесты (validate-data-spec.py)
  contracts/         # OpenAPI / JSON Schema
  design.md          # UI: экраны, UI-ID, отклонения от kit (коротко)
  decisions.md       # ADR-lite, 3–6 строк на решение
  README.md          # ГЕНЕРИРУЕТСЯ: generate-module-docs.py (обзор + матрица трассируемости)
  increments/<NNN-slug>/
    brief.md         # 20–30 строк: цель, ID, план по доменам, вне скоупа
    delta.yaml       # add/change/remove к spec.yaml / data-spec.yaml
    verdicts.yaml    # вердикты 3 гейтов (validate-verdicts.py)
```

Шаблоны: `docs/templates/module/`. Evidence (логи тестов, скриншоты, отчёты T0) — **CI artifacts**, не коммитятся.

## Жизненный цикл инкремента

1. **Открыть:** `increments/<NNN-slug>/brief.md` + `delta.yaml` (planner; в fast-лейне planner+generator — один проход).
2. **Spec-гейт** (full): чек-листы intake…contracts по brief + delta → запись в `verdicts.yaml`.
3. **Код:** реализация с `#[Implements('ID')]`, тесты с `#[Covers('ID')]` (`app/Support/Attributes`).
4. **Code-гейт:** `git diff` + вывод T0 → `verdicts.yaml`.
5. **Acceptance-гейт** на dev-стенде (+ visual-qa для UI) → `verdicts.yaml`.
6. **Release:** `validate-verdicts.py --release-ready` (скрипт, без LLM). Деплой — только dev/stand.
7. **Закрыть:** дельту консолидировать в `spec.yaml`/`data-spec.yaml`, перегенерировать README,
   `brief.md`/`delta.yaml` удалить (история в git), `verdicts.yaml` оставить как запись аудита.

## Трассируемость без ручных матриц

`python3 scripts/ci/generate-module-docs.py` сканирует `#[Implements]` / `#[Covers]` в PHP и строит таблицу
REQ → реализация → тесты → статус (covered/partial/missing). В CI: `--check` (README актуален, нет ссылок
на несуществующие ID модуля); `--strict` — каждый `must` реализован и покрыт.

## Что исчезает по сравнению с v1

| v1 (docs/epic/<epic>/plans/<role>/…) | v2 |
|---|---|
| 24 plan/output файла триад на эпик | `brief.md` + `delta.yaml` на инкремент |
| 12 `audit-notes.md` (проза) | 1 `verdicts.yaml` (3 записи, findings со ссылками на код) |
| ручные матрицы трассируемости | генерируемый README из атрибутов |
| evidence-файлы в репо | CI artifacts |
| эпик-доки навсегда | дельта сливается в модуль и удаляется |

Эпики v1 (`docs/epic/`) продолжают проверяться старыми валидаторами до закрытия; новые фичи — v2.
См. также `docs/process/audit-gates.md`, `docs/process/model-routing.md`.
