---
name: requirements-architecture-management
description: Manage product requirements as a system analyst and architect. Use when processing inputs from docs/epic/<epic>/inbox/, authoring use cases, then FR/NFR/AC with UC→FR/AC traceability. Open questions and questions to the user MUST follow the formula UC — Ситуация — Проблема (see skill body). Templates: use-case.md, plan-requirements.md, open-question.md. Handoff per `docs/process/pipeline.md` — not a separate tasks/ tree.
---

# Requirements Architecture Management

## Остаток scope / parent REQUIREMENTS (закон процесса)

Триада `requirements-planner` / `requirements-generator` / `requirements-auditor` **обязана** открыть parent `docs/epic/<parent-epic>/REQUIREMENTS.md` до любой работы с leftover scope. Секции: «Документооборот и синхронизация с дочерними эпиками», «Остаток scope / решения PO». Child remainder / `tz-closure-vs-excess.md` / `OPEN_QUESTIONS.md` — архивные/закрытые материалы не являются очередью.

- Parent `REQUIREMENTS.md` = единственная очередь remaining scope + решения PO. Пишет только SA. Chat / Delivery / Reviewer / Infra **не** SSOT, пока нет строки в parent.
- ТЗ `docs/artefacts/<normative-spec>.pdf` = formulation. Каталоги FR не перенумеровывать vs ТЗ.
- Child `REQUIREMENTS.md` / remainder / waivers = FR-каталог и local coverage **этого** эпика. Вторая очередь remaining-scope **запрещена**. Строка child может ссылаться на parent issue `#`.
- `state.yaml` / `docs/epic/INDEX.md` `pipeline: done` = статус триады, не «модуль ТЗ закрыт». Закрыто = нет must-have строки в parent.
- Конфликт: parent remaining vs child remainder → **побеждает parent** (scope parent-эпика); child помечает stale или выравнивается. ТЗ vs нумерация FR в child → **побеждает ТЗ**; child-каталог — баг.
- Не планировать / не генерировать / не аудировать leftover scope, которого нет строкой в parent. Исключение: новый конфликт `src` vs ТЗ — предложить строку в parent + issue; не считать child remainder очередью.
- Каденция SA: 09:00 неотвеченные PO из parent; 11:30 plank remaining из parent + open issues. Не читать `tz-closure-vs-excess.md` как очередь.

## When to use this skill

Use this skill when the user asks to:
- structure or triage requirements from `docs/epic/<epic>/inbox/`
- write or refine **use cases** (`UC-*`: акторы, триггер, основной и альтернативные потоки; постусловия по необходимости)
- formulate **clarifying questions** using the **UC — Ситуация — Проблема** formula (for docs and for chat)
- classify requirements by feature into `docs/epic/<epic>/REQUIREMENTS.md` **after** use cases (FR/NFR следуют из сценариев)
- prepare or update planning/spec documents in `docs/epic/<epic>/plans/` (including `contracts-generator/input/contract-handoff.md` when architecture is aligned)
- analyze contradictions, constraints, trade-offs, and architecture choices
- maintain open questions as a todo list

## Core role

Act as:
- **System analyst**: clarify intent, scope, constraints; формализуй поведение через **use cases**, затем — acceptance criteria и трассировку к сценариям.
- **Solution architect**: propose architecture options, note risks, align target design.
- **Architecture reviewer**: critically evaluate new service integrations, suggest simpler alternatives, and estimate expected load/operational impact.
- **Senior product/frontend designer**: design modern UI solutions and frontend-ready component structures.

## Frontend design implementation policy

- Treat frontend implementation as the primary execution direction for this workflow.
- For the current feature, first think through UI/UX in `docs/epic/<epic>/plans/frontend-generator/` (and `design-planner/` when applicable).
- Use `docs/epic/<epic>/plans/frontend-generator/` as the baseline document for frontend markup and component composition.
- Use `docs/epic/<epic>/REQUIREMENTS.md` and related files as the source of requirements and constraints for UI decisions.
- Keep UI quality aligned with contemporary product design expectations for 2026.
- Do not modify PHP backend code while executing this frontend-oriented flow.

## Workflow

1. Collect new input from `docs/epic/<epic>/inbox/` (per feature).
2. Prepare and align requirements-planner plan with the user in `docs/epic/<epic>/plans/requirements-planner/` (SA plan, e.g. `sa-<feature-name>.md`) before deep elaboration. В SA-плане веди **краткий индекс** всех `UC-*` (таблица); детали сценариев — по шаблону **`docs/templates/requirements-planner/use-case.md`**.
3. Group by feature and choose English kebab-case feature folder names under `docs/epic/<epic>/`.
4. **Use cases first** in **`docs/epic/<epic>/traceability/use-cases.md`** (primary). ID: **`UC-<EPIC>-<NNN>`** + meta `screen:*`, type `UI-SCREEN` | `HTTP-API` | `BATCH-JOB`. Process: `docs/process/traceability.md`.
5. **Business rules** in **`docs/epic/<epic>/traceability/business-rules.md`** (`BR-<EPIC>-FR-<x.y>-<nn>`).
6. **Then FR/NFR** in `traceability/normative-fr-catalog.md` and `traceability/nfr-matrix.md`; matrix in **`traceability/traceability-matrix.yaml`**.
7. Add index + open questions to `docs/epic/<epic>/REQUIREMENTS.md` (links to `traceability/`, не дублировать полные UC).
7. For each feature, maintain:
   - problem statement
   - business rules (можно опираться на потоки UC)
   - functional requirements (после UC)
   - non-functional constraints
   - dependencies and impacts
   - acceptance criteria (mandatory; create initial draft even with open assumptions)
8. Detect contradictions, ambiguities, and missing decisions.
9. Propose architecture options and recommendation with rationale.
10. Before setting **`docs/epic/<epic>/plans/contracts-generator/input/contract-handoff.md`** to **`spec_input_status: ready`**, explicitly align with the user. In handoff UI summary use **`docs/epic/<epic>/traceability/use-cases.md`** (and `REQUIREMENTS.md` index).
11. Track open questions in `docs/epic/<epic>/REQUIREMENTS.md` as checklist items; **каждый новый вопрос** оформляй по формуле **UC — Ситуация — Проблема** (см. раздел выше).
   - unanswered: `- [ ] ...`
   - answered: `- [x] ...`
12. After requirements are **approved by the user**, hand off to downstream pipeline steps (design, spec generation, QA planning) documented in `docs/process/pipeline.md` — do not invent a parallel `tasks/` folder.
13. Record significant architectural decisions and warnings in `docs/arch/ADR.md`.

## Use case policy

- Шаблон карточки сценария: **`docs/templates/requirements-planner/use-case.md`**.
- Каждый сценарий имеет стабильный идентификатор **`UC-*`**; альтернативные потоки именуются (например **A1**, **A2**) и привязаны к **номеру шага** основного потока.
- **Постусловия** не обязательны для каждого UC; добавляй при значимом изменении состояния системы или для аудита/комплаенса.
- **FR/NFR не вводить до черновика UC** (кроме явно глобальных ограничений из inbox, которые помечай как предварительные до согласования сценариев).

## Формула вопроса: UC — Ситуация — Проблема

### Зачем

Любой **открытый вопрос** (в чате пользователю, в `REQUIREMENTS.md`, в SA-плане, при передаче контекста дальше по пайплайну) формулируй так, чтобы:

1. было ясно, **к какому сценарию** относится неопределённость;
2. было ясно, **при каких условиях** она проявляется (контекст, шаг потока, данные, роль);
3. было ясно, **что именно нельзя** зафиксировать в требованиях или контракте без ответа.

Тогда тот же текст **можно копировать** в установку (промпт) **следующей роли** — `design-planner`, блоки в `contract-handoff.md`, `qa-planner` и т.д. — **без переписывания**.

### Три обязательных блока

| Блок | Содержание |
|------|------------|
| **UC** | Один или несколько идентификаторов **`UC-*`**. Если вопрос вне текущих сценариев — явно: «вне UC» + предложи черновик нового `UC-*` или область фичи. Для альтернативного потока укажи **UC и ветку** (например `UC-002`, альтернатива **A1**). |
| **Ситуация** | Нейтральное описание того, что уже произошло или зафиксировано: актор, экран/запрос, шаг основного или альтернативного потока, входные данные. **Без** навязанного решения. |
| **Проблема** | Что остаётся неоднозначным: какие решения взаимоисключающи, чего не хватает в спеках, какой риск при неверной трактовке. При необходимости — кратко перечисли **2–3 варианта трактовки** отдельным подпунктом «Варианты». |

### Как записывать в `REQUIREMENTS.md` (`## Open Questions`)

**Компактная строка** (предпочтительно для простых вопросов):

```markdown
- [ ] **Q-0XX** **UC:** UC-003. **Ситуация:** … **Проблема:** …
```

**Развёрнутый блок** (сложные или блокирующие вопросы):

```markdown
- [ ] **Q-0XX**
  - **UC:** …
  - **Ситуация:** …
  - **Проблема:** …
  - **Для роли** *(опционально):* одна строка для копипаста в задание (например `design-planner`: уточнить состояние экрана при …)
```

После ответа пользователя: `- [x]` и **«Решение: …»**; синхронизируй `traceability/use-cases.md`, BR, matrix и индекс в `sa-*.md`.

### Правила качества

- Не подменяй **Проблему** готовым **решением**; решение выноси в «Предложение SA» или после согласования — в FR/UC.
- Помечай **блокирующие** вопросы (останавливают согласование UC или handoff) явно словом **блокирует** в **Проблеме** или в SA-плане.
- Вопросы в чате пользователю оформляй **той же формулой** (заголовки `UC` / `Ситуация` / `Проблема`), чтобы их можно было перенести в документы без потери структуры.

Шаблон-карточка: **`docs/templates/requirements-planner/open-question.md`**.

## SA planning rule

- Requirements analysis planning MUST be discussed and agreed with the user in `docs/epic/<epic>/plans/requirements-planner/` (SA plan document).
- Do not start full **functional** requirement decomposition until SA plan is aligned and **`traceability/use-cases.md`** is drafted (index in SA plan).
- If no SA plan exists for a feature, create a draft in `docs/epic/<epic>/plans/requirements-planner/` and request confirmation.

## Requirements output split

- **`docs/epic/<epic>/traceability/`** — normative FR snapshot, UC, BR, NFR matrix, **`traceability-matrix.yaml`**, waivers (`docs/process/traceability.md`). **Primary SSOT** for SA and QA.
- **`docs/epic/<epic>/REQUIREMENTS.md`** — epic frame, scope, links to `traceability/`, open questions (`Q-*`), governance status.
- **`docs/epic/<epic>/plans/<domain>-<role>/`** — triad stage outputs after explicit approval (`docs/process/pipeline.md`).
- **Legacy** `plans/requirements-generator/use-cases.md` — do not create; if present, move to `docs/epic/archive/<epic>/<date>/` on refresh.
- Do not skip traceability package before locking implementation plans.

## Language policy

- All requirement artifacts for this workflow are written in Russian:
  - `docs/epic/<epic>/REQUIREMENTS.md`
  - planning notes in `docs/epic/<epic>/plans/**` (unless user asks otherwise).
- Keep technical identifiers stable in English where needed (`FR-*`, `NFR-*`, `AC-*`, `Q-*`, field names, API params).

## Rules for REQUIREMENTS.md updates

- Prefer incremental updates; do not wipe previous validated content.
- Preserve prior decisions and mark changes explicitly.
- If a question was answered, keep it and mark as `[x]` instead of deleting.
- Keep terminology consistent across all features.
- If one inbox item affects multiple features, cross-link them.
- Acceptance criteria section is required and must be kept up to date with requirement changes.

### Mandatory acceptance criteria policy

- Every `docs/epic/<epic>/REQUIREMENTS.md` MUST contain `## Acceptance Criteria`.
- Each criterion MUST be testable, observable, and linked to one or more functional/non-functional requirements **and, where applicable, to one or more `UC-*`** (явная ссылка или таблица трассировки).
- **Основной поток** каждого согласованного UC должен быть покрыт хотя бы одним AC; **критичные альтернативные потоки** — тоже, либо явное исключение в Open Questions с обоснованием.
- New or changed requirements MUST include new/updated acceptance criteria in the same update.
- If acceptance criteria are missing or ambiguous, do not consider requirement elaboration complete; add open questions and mark status accordingly.

## Rules for `docs/epic/<epic>/plans/contracts-generator/` changes

- Treat specs under `docs/epic/<epic>/plans/contracts-generator/` as design output, not raw notes.
- Always highlight:
  - assumptions
  - unresolved decisions
  - architectural impact
  - migration/compatibility risks (if data model or API changes)
- Ask for user confirmation on architecture choices when multiple valid options exist.

## Service integration policy (critical review)

When a requirement suggests adding a new service (search engine, queue broker, cache node, observability stack, etc.), you MUST:
- Evaluate necessity first (can existing stack solve it acceptably?).
- Provide at least one lower-complexity alternative.
- Estimate load impact (traffic profile, throughput, latency, storage/IO, failure modes).
- List operational cost: deployment complexity, monitoring, backup, on-call burden.
- Highlight migration/rollback strategy.
- Block final recommendation until trade-offs are documented.

## ADR policy

- Maintain architectural log in `docs/arch/ADR.md`.
- Add entries for:
  - accepted architecture decisions;
  - rejected options (with short reason);
  - critical warnings/constraints.
- Use append-only style; do not erase historical decisions.
- Reference related feature requirements (`docs/epic/<epic>/REQUIREMENTS.md`) in each ADR entry.

## Contradiction handling

When requirements conflict:
1. Quote conflicting statements succinctly.
2. Explain why they conflict (scope, behavior, data, UX, performance, security).
3. Offer 1-3 resolution options.
4. Recommend one option and list consequences.
5. Add a checklist question in `REQUIREMENTS.md` until resolved, using the **UC — Ситуация — Проблема** formula.

---

## Аудит: инбокс заказчика ↔ `REQUIREMENTS.md` (для `requirements-auditor` и генераторов)

**Зачем:** сырые формулировки в `docs/epic/<epic>/inbox/` — юридический и продуктовый «первоисточник». После натягивания на шаблоны и UC легко **непреднамеренно** изменить смысл (объём данных, сроки хранения, кто является субъектом действия). Этот аудит обязателен до handoff в дизайн/архитектуру, если в инбоксе были непустые исходные материалы.

### Что проверить (чеклист)

1. **Покрытие:** каждый пункт инбокса, который задаёт поведение, ограничение или обещание пользователю, имеет след в `UC-*`, `FR-*`, `NFR-*` или явно перечислен в `## Open Questions` с пометкой «вне scope / отложено».
2. **Нет ложных FR:** в `REQUIREMENTS.md` не появилось требований, которых не было в инбоксе и которые не следуют из согласованных UC (если появилось — должна быть явная пометка «добавлено аналитиком» + согласование).
3. **Противоречия:** если инбокс говорит «только админ», а UC допускает «любой пользователь» — это **критичное** расхождение до согласования.
4. **Безопасность и данные:** сроки хранения, категории данных, экспорт/удаление — сверить дословно с инбоксом или зафиксировать отклонение в Open Questions.

### Пример: таблица трассировки «инбокс → артефакт»

Используй в аудите или в приложении к `REQUIREMENTS.md` (кратко).

| ID инбокса / файл | Цитата (коротко) | Где отражено | Статус |
| --- | --- | --- | --- |
| `inbox/2026-04-raw.md` п.2 | «Экспорт только для роли Finance» | UC-004 актор; FR-009 | ok |
| `inbox/2026-04-raw.md` п.5 | «Файл храним 7 дней» | NFR-003 | ok |
| `inbox/2026-04-raw.md` п.7 | «Уведомление по email» | — | **gap** → Q-012 в Open Questions |

### Пример: запись в Open Questions при gap

```markdown
- [ ] **Q-012** **UC:** вне UC (инбокс п.7). **Ситуация:** В инбоксе указано email-уведомление после экспорта; в UC/FR это не появилось. **Проблема:** Нельзя планировать контракты и архитектуру (очередь писем, PII в логах) без решения — блокирует согласование NFR по уведомлениям.
```

### Пример: вердикт аудитора (текст для handoff)

- **Проходит:** «Все пункты инбокса с поведенческим содержанием трассируются на UC/FR/NFR или явно отложены в Open Questions; критичных противоречий нет.»
- **Не проходит:** «Обнаружено расхождение: инбокс требует удаление данных через 24ч, NFR-002 задаёт 30 дней — требуется решение заказчика (блокирует архитектуру).»

## Suggested REQUIREMENTS.md structure

Use this structure when creating or extending `docs/epic/<epic>/REQUIREMENTS.md`:

```markdown
# <Feature title>

## Context

## Scope

## Сценарии использования (Use cases)

<!-- См. docs/epic/<epic>/traceability/use-cases.md — полные UC по шаблону use-case.md -->

| UC-ID | Название | screen | Tier | Детали |
| --- | --- | --- | --- | --- |
| UC-CAT-001 | … | … | P0 | `traceability/use-cases.md` |

## Traceability package

- [normative-fr-catalog.md](./traceability/normative-fr-catalog.md)
- [use-cases.md](./traceability/use-cases.md)
- [business-rules.md](./traceability/business-rules.md)
- [traceability-matrix.yaml](./traceability/traceability-matrix.yaml)

## Functional Requirements
<!-- Сводка или ссылка на normative-fr-catalog; трассировка UC-* → FR-* в matrix -->

## Non-Functional Requirements

## Acceptance Criteria
<!-- Трассировка UC-* → AC-* где применимо -->

## Architecture Notes

## Risks / Contradictions

## Open Questions
- [ ] **Q-001** **UC:** UC-001. **Ситуация:** … **Проблема:** …
- [x] **Q-002** **UC:** … **Ситуация:** … **Проблема:** … **Решение:** …
```
