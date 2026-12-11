# Шаблон: бизнес-правило (BR)

Один блок на правило в `docs/epic/<epic>/traceability/business-rules.md`.

**Не включает:** security (SR*), performance (TR*) — они в `nfr-matrix.md`.

**ID:** `BR-<EPIC>-FR-<x.y>-<nn>` (например `BR-CAT-FR-4.8-01`).

---

## BR-CAT-FR-4.8-01: краткое название правила

| Поле | Описание |
| --- | --- |
| **FR** | FR-4.8 |
| **Объект(ы)** | `Order`, `Customer` — сущности или связь |
| **Semantic** | `semantic:offer.hidden.public-excluded` (если смысл общий с другими BR) |
| **Tier** | P0 \| P1 \| P2 |

### Правило

Чёткая формулировка, пригодная для **атомарного assert** (unit/API).

### Пример / оракул

- Условие: …
- Тогда: …
- Иначе: …

### Трассировка

- **UC:** UC-CAT-003 (если проверяется в UI-потоке)
- **AC:** AC-1 в UC-CAT-003
- **Тесты:** IT-… / unit `OrderVisibilityTest` — теги `br:`, `semantic:`

### Delta

- `delta:none` \| `scope` \| `approved` … + `ref:Q-*` при изменении

---

## Памятка

- Одно правило — один оракул; составные сценарии → несколько BR + один `semantic:*`.
- Дубликаты смысла между BR — **норма**; тесты помечают общий `semantic:`.
