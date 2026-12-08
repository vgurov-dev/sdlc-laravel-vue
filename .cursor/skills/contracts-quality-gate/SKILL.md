---
name: contracts-quality-gate
description: Contracts triad skill enforcing unambiguous API/DB/Inertia contracts with required/optional/nullability semantics and downstream implementability checks.
---

# Contracts Quality Gate

## Trigger

Activate during contracts domain execution and whenever contract ambiguity blocks backend/frontend implementation.

## Target roles

- `contracts-planner`
- `contracts-generator`
- `contracts-auditor`

## Workflow

1. Gather requirements, architecture constraints, and design assumptions.
2. Define contract fields with required/optional/nullability semantics.
3. Encode invariants (validation, transitions, relationship constraints).
4. For Inertia UI: include `uiState`, per-region UX states, responsive notes from approved `design-spec-no-figma.md`.
5. Verify downstream implementability for backend/frontend/qa.
5. Produce auditor handoff verdict (`approved` | `rejected` | `blocked`).

## Output contract

- `docs/epic/<epic>/plans/contracts-generator/*.md`
- Handoff packet to backend/frontend planners.

## Must

- Distinguish omitted vs nullable semantics.
- Provide contract-level invariants and error behavior.
- Map contract sections to requirement IDs.

## Must Not

- Leave required fields ambiguous.
- Rely on undocumented defaults.
- Merge incompatible API/DB/UI semantics without explicit migration path.

## Acceptance Checks

- Ambiguity checklist passes.
- Required/optional/nullability semantics are explicit.
- Downstream roles report no blocking unknown fields.

## Borderline Cases

- Temporary compatibility fields are allowed only with deprecation timeline.
- If design and contract diverge, contract must record chosen source-of-truth.

## Failure / Blocked Response

- Ambiguous contract -> `blocked` with explicit unresolved fields.
- Contradictory requirements -> `failed` with proposed reconciliation paths.

## References

- https://spec.openapis.org/oas/latest.html
- https://www.speakeasy.com/openapi/schemas/null

---

## Безопасность и соответствие best practice (примеры)

Контракт — не только «поля JSON», но и **кто что может**, **что утечёт при ошибке**, **какие данные нельзя отдавать на клиент**.

### Пример: явная семантика null vs отсутствие поля

В тексте контракта (OpenAPI или таблица полей Inertia) для каждого поля укажи:

| Поле | Обязательное? | Nullable? | Кто видит | Примечание |
| --- | --- | --- | --- | --- |
| `user.email` | да | нет | owner, admin | не отдавать в публичном API |
| `export.download_url` | нет | да | owner | одноразовый токен; TTL 10 мин |

**Плохо:** «email может быть null» без уточнения — это и отсутствие пользователя, и GDPR-маскирование, и баг фронта.

### Пример: ошибки API (единое поведение)

```yaml
# Фрагмент соглашения об ошибках (в markdown контракта)
ErrorResponse:
  properties:
    message: { type: string, description: "Безопасное для UI сообщение" }
    code: { type: string, enum: [VALIDATION, FORBIDDEN, NOT_FOUND, RATE_LIMIT] }
  required: [message, code]
```

Запрещено: отдавать в проде stack trace или внутренние пути в `message`.

### Пример: проверка против архитектуры

Перед approve `contracts-auditor` сверяет:

- Любая мутация, описанная в контракте, имеет **policy** в `REQUIREMENTS.md` / архитектуре (или явный публичный endpoint с rate limit).
- Поля, помеченные как «только сервер», **отсутствуют** в Inertia props для гостя (таблица «route → props → роль»).

### Пример: reject контракта (формулировка)

```markdown
## Verdict: rejected
- **CON-003:** Для `POST /api/v1/exports` не указано поведение при 429; фронт не сможет реализовать retry без договорённости.
- **SEC-001:** В ответе предлагается `internal_job_id` — не описано, может ли его видеть клиент; при публичном API это утечка внутренней схемы.
```

## Пример: трассировка на требования

В шапке каждого раздела контракта укажи строку:

`Traces: FR-004, FR-009, NFR-002 | UC-003`

Так `qa-planner` и `backend-auditor` проверяют покрытие без угадываний.
