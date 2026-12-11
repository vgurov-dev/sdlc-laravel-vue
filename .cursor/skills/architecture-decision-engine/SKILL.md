---
name: architecture-decision-engine
description: Architecture triad skill for producing auditable architecture decisions with alternatives, trade-offs, and capacity profiles (1/5/15 RPS) before contracts stage.
---

# Architecture Decision Engine

## Trigger

Activate when architecture domain starts or when service boundaries/dependency choices are required.

## Target roles

- `architecture-planner`
- `architecture-generator`
- `architecture-auditor`

## Workflow

1. Read requirements and upstream handoff evidence.
2. Define at least two viable architecture options.
3. Evaluate trade-offs (cost, complexity, operational risk, lock-in).
4. Produce architecture decision artifact with capacity profile `1/5/15 RPS`.
5. Validate readiness for contracts handoff.

## Output contract

- `docs/epic/<epic>/plans/architecture-generator/architecture.md`
- Accepted decisions → `docs/arch/ADR.md` index + `docs/arch/adr/ADR-NNNN-*.md`; overview → `docs/arch/ARCHITECTURE_VISION.md` (skeletons in `docs/templates/arch/`).
- Handoff packet to `contracts-planner` (or `pipeline-orchestrator` on reject path).

## Must

- Use explicit option comparison.
- Include dependency and scalability reasoning.
- Include non-goals and deferred risks.
- **Load and hardware:** elicit and document **where the system is expected to run** (e.g. VPS RAM/CPU, Docker Compose profile, single-host vs split). The architecture triad **owns** order-of-magnitude **load/capacity** reasoning (batch sizes, worker and DB timeouts, bottlenecks). If requirements state **no hard time/SLA ceilings** until hardware is known (**DELTA-SLA-001** pattern), keep **IQ-013**-style numbers as **design/monitoring** targets in `architecture.md`, not as product SLA — still document engineering assumptions. Rule: `.cursor/rules/architecture-load-and-capacity.mdc`.

## Must Not

- Select architecture from preference only.
- Skip capacity and bottleneck analysis.
- Start contracts stage without `architecture-auditor` → `verdict=approved`.

## Acceptance Checks

- Required sections exist in architecture artifact.
- Option matrix includes rationale for rejected alternatives.
- Handoff includes evidence links and explicit verdict (`approved` | `rejected` | `blocked`).

## Borderline Cases

- In `fast` lane, compact option matrix is allowed but still requires at least two options.
- Temporary workaround is allowed only with explicit debt note and removal condition.

## Failure / Blocked Response

- Missing upstream inputs -> `blocked` with actionable list.
- Unresolvable architecture risk -> `failed` with recovery options.

## References

- https://adr.github.io/
- https://aws.amazon.com/blogs/architecture/master-architecture-decision-records-adrs-best-practices-for-effective-architecture-decision-making/

---

## Security-first (обязательная рамка)

Перед выбором библиотек и «красивого стека» фиксируй **классы угроз** и **данные**, которые движутся через систему. Если вариант решения противоречит NFR безопасности или требует заведомо рискованную зависимость — такой вариант **не передаётся** в генератор как допустимый baseline.

### Пример: что считать критичным нарушением (блок до исправления требований/дизайна)

- Хранение персональных данных в открытом виде там, где в `REQUIREMENTS.md` задано шифрование at-rest.
- Выбор клиентской библиотеки с известными критическими CVE без плана изоляции/обновления и без согласования с аудитором.
- Предложение «отправлять секреты API в браузерное localStorage» при NFR «секреты только на сервере».

### Пример: мини-чеклист угроз (для текста в `architecture.md` или плана)

| Класс | Вопрос | Пример формулировки в документе |
| --- | --- | --- |
| Утечка данных | Кто видит PII? | «PII только role Admin; в логах — маскирование email.» |
| Подделка запроса | CSRF / подпись webhook? | «Мутации только с SameSite + CSRF-токен Fortify.» |
| Эскалация привилегий | Где проверяется policy? | «Policy `ExportPolicy::view` на контроллере и в Job.» |
| Небезопасные зависимости | Откуда берётся пакет? | «Только packagist/npm registry; pin версии; ежеквартальный audit.» |

---

## Граница planner vs generator (с примерами)

| Ответственность | **architecture-planner** | **architecture-generator** |
| --- | --- | --- |
| Альтернативы | Список **кандидатов** (2+) и **критерии сравнения** | **Итоговая** таблица решения + отклонённые варианты с причиной |
| Исследование | «Что нужно выяснить» (вопросы, риски, ссылки на NFR) | Зафиксированные **выводы** и допущения |
| Объём | План и рубрика | Документ `architecture.md` с разделами по канону пайплайна |
| RPS | План замеров/допущений по нагрузке | Профили `1/5/15 RPS`, узкие места, митигации |

**Пример выхода planner** (фрагмент плана, не финальная архитектура):

```markdown
## Критерии выбора очереди
- Операционная сложность (у нас уже Redis)
- At-least-once vs exactly-once для экспорта
- Ретеншн сообщений при падении воркера

## Кандидаты
1. Laravel Queue + Redis (встроенно)
2. Отдельный RabbitMQ (если появится межсервисный обмен)

## Открыто до генератора
- Нужен ли DLQ для failed export jobs? (зависит от FR-012)
```

**Пример выхода generator** (фрагмент `architecture.md`):

```markdown
## Solution options and decision
**Выбрано:** Laravel Queue + Redis, driver `redis`, отдельная очередь `exports`.
**Отклонено:** RabbitMQ — избыточно для одного приложения; нет команды на сопровождение.

## Library decision table (backend/frontend)
| Область | Выбор | Версия | Почему безопасно / риск |
| --- | --- | --- | --- |
| Очередь | `illuminate/queue` + `predis` | *как в composer.lock* | Нет хранения PII в Redis; только job id + ссылка на row |
```

---

## Пример: матрица опций (минимум две жизнеспособные)

```markdown
| Опция | Плюсы | Минусы | Когда подходит |
| --- | --- | --- | --- |
| A: синхронный экспорт в HTTP | Проще | Таймауты, блокировка воркера PHP | <100 строк, редко |
| B: фоновый Job + файл в storage | Масштабируется | Нужны права на диск, очистка | Типичный кейс |
```

Выбранная строка должна быть **явно** помечена (`**Выбрано: B**`) и связана с NFR/FR.

---

## Пример: профили нагрузки `1 / 5 / 15 RPS`

```markdown
## Capacity profiles
### 1 RPS
- Узкое место: запись в `exports` + диск.
- Митигация: индекс по `user_id,status`.

### 5 RPS
- Узкое место: очередь Redis + воркеры.
- Митигация: `numprocs=2`, rate limit на создание экспорта.

### 15 RPS
- Узкое место: БД при пиковых listing.
- Митигация: вынести listing на read-replica или кэш (отложено — см. Non-goals).
```

---

## Пример: fail / blocked для orchestrator

- **blocked:** «В REQUIREMENTS.md нет NFR по хранению экспорта; нельзя выбрать S3 vs local disk.»
- **failed:** «Два FR требуют взаимоисключающее поведение при одном API; нужно решение продукта.»
