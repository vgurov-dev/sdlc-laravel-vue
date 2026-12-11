# Шаблон: сценарий использования (use case)

Копируй блок для **каждого** сценария в `docs/epic/<epic>/traceability/use-cases.md`.

Процесс: `docs/process/traceability.md`.

**Порядок SA:** ТЗ → `normative-fr-catalog.md` → **use cases** → **BR** → **AC** → матрица.

**ID:** `UC-<EPIC>-<NNN>` (например `UC-CAT-003`).  
**Подэкран:** meta `screen:<name>` (например `screen:filters`) — один UC на подэкран, не на весь route.

**Тип UC:** `UI-SCREEN` | `HTTP-API` | `BATCH-JOB`

---

## UC-CAT-003: краткое название сценария

| Поле | Описание |
|------|----------|
| **Тип** | UI-SCREEN |
| **Screen** | `screen:filters` |
| **Акторы** | … |
| **Предусловия** | … |
| **Триггер** | … |

### Основной поток

1. …
2. …

### Альтернативные потоки

- **A1** (от шага …): … — **тест обязателен** (tier P0/P1)
- **A2** (от шага …): …

### Acceptance criteria

- **AC-1:** … (атомарный assert)
- **AC-2:** …

### Трассировка

- **FR:** FR-4.8, …
- **BR:** BR-CAT-FR-4.8-01
- **Semantic:** `semantic:…` (если есть)
- **Tier:** P0

### Delta

`delta:none` | `scope` | `approved` … + `ref:Q-*` / `ref:GAP-*`

---

## Памятка по качеству

- Однозначный UC = **нет противоречий** в связанных FR/BR + каждый AC → атомарный assert.
- Все альтернативы из ТЗ в scope — в UC; на P0/P1 альтернативы — тесты по tier.
- Без покрытия AC — строка в `waiver-registry.md` или `Q-*` в Open Questions.
