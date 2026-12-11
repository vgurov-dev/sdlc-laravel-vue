---
name: qa-bootstrap-gate
description: Minimal QA gate for bootstrap-lane epics (greenfield platform bootstrap). Defines reduced BQA-* evidence — health smoke, CI gate function, compose baseline — replacing full qa skills that require an application, tests, or TestOps stack which do not exist yet.
---

# QA Bootstrap Gate

**Status:** active — lane `bootstrap` in `docs/process/config.yaml`.

## Why this skill exists (Q4 rationale)

В bootstrap-эпике стадия `qa` — **required**, но обычные qa-скиллы не могут отработать:

| Скилл | Почему падает на bootstrap |
| --- | --- |
| `qa-executor-phpunit` | Требует полный compose-стек и тесты приложения — приложения ещё нет |
| `qa-testing-workflow` | Требует TestOps/Playwright MCP self-check — TestOps-эпика ещё не было |
| Integration gate (`rules.md`) | «unit-only → blocked» — юнитов нет вообще |

Без этого скилла у qa-auditor два плохих выбора: `blocked` (каскад P7) или молчаливое игнорирование правил. Скилл задаёт **другой полный чеклист** (BQA-*), а не ослабление: fail-closed сохраняется — все пункты проверяемы на bootstrap-объёме.

**Разграничение ролей:**

- `infrastructure-auditor` владеет INF-* (compose config, ps, CI jobs существуют);
- `runtime-auditor` — полное здоровье стека;
- **`qa-bootstrap-gate`** — верификация против **AC из REQUIREMENTS** bootstrap-эпика: «поставленное соответствует требованиям», трассировка AC → evidence. Ссылается на INF-*/runtime evidence, не дублирует их.

## When to use

- Эпик с `lane: bootstrap` в `state.yaml` — **вместо** `qa-executor-phpunit` / `qa-testing-workflow`.
- **Не использовать** в fast/standard/critical — там действуют обычные qa-скиллы.
- Как только в репо появляется приложение с тестами (обычно PR-4 манифеста) — следующие эпики идут через полный QA-стек.

## Target roles

- `qa-planner` (bootstrap scope)
- `qa-generator`
- `qa-auditor`

## BQA checklist (mandatory evidence)

| ID | Check | Pass criterion | Источник |
| --- | --- | --- | --- |
| BQA-01 | Health endpoint через edge | `curl -sfI http://<host>/<qa.health_endpoint>` → 200 **через nginx/edge-сервис**, не напрямую в app | `project-profile.yaml` → `qa.health_endpoint`, `compose.http_service` |
| BQA-02 | Compose baseline | Все `compose.required_up` сервисы Up; healthchecks определены для daemon-сервисов | ссылка на INF-02 evidence инфра-аудитора |
| BQA-03 | CI gates функционируют | Каждый job из `ci.blocking_jobs` **профиля на момент проверки** присутствует в workflow и отработал на PR (green или guarded no-op); профиль пополняется по мере включения gates | GitHub checks на PR + `project-profile.yaml` |
| BQA-04 | CI fail-closed проверен | Минимум один blocking gate продемонстрировал **red→green** (например, намеренно сломанный validator-тест в draft-коммите или зафиксированный red из истории PR) | ссылка на run |
| BQA-05 | AC traceability | Каждый AC из REQUIREMENTS bootstrap-эпика → строка BQA-* или INF-* | таблица в qa-plan |
| BQA-06 | Профиль соответствует реальности | Значения `compose.*` в `project-profile.yaml` совпадают с фактическим `docker compose config --services` | вывод команды |

## Must

- Читать `project-profile.yaml` (корень репо) первым шагом; нет файла → `blocked`.
- Прогонять BQA-01/BQA-06 командами **в окружении Cursor** на ветке PR, фиксировать вывод в evidence (не «должно работать» / не «прогнали на стенде»).
- BQA-04: проверка, что gate умеет падать, обязательна — зелёный CI без доказанного fail-closed не принимается.
- Трассировать каждый пункт к AC bootstrap-эпика.

## Must not

- Требовать PHPUnit-suite, TestOps, ReportPortal, Playwright MCP — их объём наступает со следующими эпиками.
- Подменять собой INF-*/runtime evidence — только ссылаться.
- Применяться вне `lane: bootstrap` (auditor обязан проверить lane в `state.yaml`).

## qa-auditor verdict rules

| Ситуация | Verdict |
| --- | --- |
| Все BQA-01…06 pass с evidence | `approved` |
| BQA-пункт fail, чинится generator'ом (например, healthcheck отсутствует) | `rejected` + remediation |
| Нет профиля / стек не поднят / CI jobs отсутствуют | `blocked` |
| Попытка применить скилл в не-bootstrap lane | `blocked` + указание на полный QA-стек |

## Output

`docs/epic/<epic>/plans/qa-auditor/audit-notes.md` — стандартный шаблон + таблица BQA-* в секции Checks.

## References

- `docs/process/config.yaml` — lane `bootstrap`, `order_overrides`, lane-scoped `hard_gates`
- `docs/process/drafts/process-reusability.md` — R1, Decisions Q4 (when present on branch)
- `docs/process/drafts/process-kit-manifest.md` — чеклист PR-5 (when present)
