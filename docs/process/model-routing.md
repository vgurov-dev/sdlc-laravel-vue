# Model routing v2 — 4 тира, лейны, 3 гейта

**SSOT:** `docs/process/model-routing.yaml`. **Проверка:** `python3 scripts/ci/check-model-routing.py` (CI, self-test kit). **Применить:** `--apply`.

## Принцип

Дорогая модель — там, где ошибку дорого найти позже; дешёвая — там, где работа шаблонная и её ловит аудитор.

| Tier | Значение по умолчанию | Кто | Почему |
| --- | --- | --- | --- |
| `reasoning` | `inherit` | `pipeline-orchestrator`, все 12 `*-auditor` (= чек-листы гейтов), `architecture-planner/generator`, `requirements-planner`, `contracts-planner`, `visual-qa-reviewer` (18) | fail-closed вердикты, архитектура, декомпозиция требований и контрактов |
| `coding` | `composer-2.5` | `requirements-generator`, `contracts-generator`, `design-*`, `infrastructure-*`, `backend-*`, `frontend-*`, `qa-planner/generator`, `skill-factory` (13) | код и структурированные спеки по готовому брифу; ошибки ловят T0 и Code-гейт |
| `fast` | `composer-2.5` | `intake-*`, `runtime-*`, `acceptance-planner/generator`, `release-planner/generator` (8) | механика без продуктовых решений; заменить на более дешёвую модель, когда появится |
| `local` | `deepseek-local` | никто по умолчанию | кастомная модель (Settings → Models, OpenAI-compatible URL); пилот — `qa-generator` (фикстуры) |

## Лейны и гейты

- `lanes.full` — гейты Spec → Code → Acceptance; `lanes.fast` — только Code, planner+generator одного домена склеиваются (`merge_planner_generator: true`, см. `next-wave.py` → `mode=planner+generator`). Code-гейт всегда независим.
- `gates.<gate>.checklists` — домены, чьи `*-auditor` правила прогоняются пачкой в одном LLM-вызове tier `reasoning`. Подробно: `docs/process/audit-gates.md`.
- `check-model-routing.py` валидирует: `version: 2`, ровно 4 тира, `default_tier`, гейты (tier, существующие `*-auditor`, чек-лист в одном гейте), лейны (gates ⊆ {spec, code, acceptance}, code обязателен).

`inherit` = модель родительской сессии. Запускайте оркестратор на сильной reasoning-модели — гейты и архитектура получат её же, генераторы уйдут на `coding`/`fast`.

## Синтаксис Cursor

Frontmatter сабагента (`.cursor/agents/*.md`): `model: inherit` или ID модели из справочника моделей Cursor, опционально с параметрами в скобках: `id[effort=high]`, `composer-2.5[fast=false]`. Алиасов тиров у Cursor нет — поэтому уровни разворачивает `check-model-routing.py --apply`, а агенты хранят конкретные значения.

Без привязки к вендору сверх Cursor: в kit только `inherit` и собственная модель Cursor (Composer). Чтобы поднять аудиторов выше модели сессии, задайте `tiers.reasoning` конкретным ID, доступным на вашем плане, и выполните `--apply`. Если модель недоступна (план, запрет админа), Cursor откатывается на совместимую — проверьте настройки плана, а не промпт.

## Как менять

1. Правка `docs/process/model-routing.yaml` (роль → tier или значение tier).
2. `python3 scripts/ci/check-model-routing.py --apply` — переписывает `model:` в агентах.
3. Новый агент без строки в `roles` — CI падает (`check-model-routing`), пока не назначен tier.

## Чего не делать

- Не ставить `coding`/`fast`/`local` аудиторам и `architecture-*`: экономия на аудите возвращается переделками.
- Не писать `model:` в агентах руками мимо YAML — CI покажет расхождение.
- Не использовать `*-fast` варианты как «дешёвые»: fast-вариант Composer быстрее, но дороже base.
