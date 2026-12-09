# Model routing — уровень модели по ролям

**SSOT:** `docs/process/model-routing.yaml`. **Проверка:** `python3 scripts/ci/check-model-routing.py` (CI, self-test kit). **Применить:** `--apply`.

## Принцип

Дорогая модель — там, где ошибку дорого найти позже; дешёвая — там, где работа шаблонная и её ловит аудитор.

| Tier | Значение по умолчанию | Кто | Почему |
| --- | --- | --- | --- |
| `strong` | `inherit` | все `*-auditor`, `architecture-*`, `requirements-generator`, `pipeline-orchestrator`, `visual-qa-reviewer` | fail-closed вердикты, архитектурные решения, декомпозиция требований (здесь теряются мелкие требования) |
| `standard` | `inherit` | планировщики, `contracts-generator`, `design-generator`, `infrastructure-generator`, `intake-generator`, `skill-factory` | решения средней цены, но с последующим аудитом |
| `cheap` | `composer-2.5` | `backend-planner`, `backend-generator`, `frontend-generator`, `qa-generator`, `runtime-generator`, `acceptance-generator`, `release-generator` | код и отчёты по утверждённому плану; ошибки ловят тесты и аудитор |

`inherit` = модель родительской сессии. Запускайте оркестратор на сильной модели — аудиторы и архитектура получат её же, генераторы уйдут на дешёвую.

## Синтаксис Cursor

Frontmatter сабагента (`.cursor/agents/*.md`): `model: inherit` или ID модели из справочника моделей Cursor, опционально с параметрами в скобках: `id[effort=high]`, `composer-2.5[fast=false]`. Алиасов уровней (`fast`, `strong`) у Cursor нет — поэтому уровни разворачивает `check-model-routing.py --apply`, а агенты хранят конкретные значения.

Без привязки к вендору сверх Cursor: в kit только `inherit` и собственная модель Cursor (Composer). Чтобы поднять аудиторов выше модели сессии, задайте `tiers.strong` конкретным ID, доступным на вашем плане, и выполните `--apply`. Если модель недоступна (план, запрет админа), Cursor откатывается на совместимую — проверьте настройки плана, а не промпт.

## Как менять

1. Правка `docs/process/model-routing.yaml` (роль → tier или значение tier).
2. `python3 scripts/ci/check-model-routing.py --apply` — переписывает `model:` в агентах.
3. Новый агент без строки в `roles` — CI падает (`check-model-routing`), пока не назначен tier.

## Чего не делать

- Не ставить `cheap` аудиторам и `architecture-*`: экономия на аудите возвращается переделками.
- Не писать `model:` в агентах руками мимо YAML — CI покажет расхождение.
- Не использовать `*-fast` варианты как «дешёвые»: fast-вариант Composer быстрее, но дороже base.
