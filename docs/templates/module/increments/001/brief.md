# Инкремент 001-<slug> — бриф

**Модуль:** `<module>` · **Лейн:** fast | standard | critical | bootstrap · **Цель (1 фраза):** …

## Что меняем (ID из spec.yaml)
- ORD-REQ-001 (новое), ORD-AC-002 (уточнение)

## План по доменам (20–30 строк на всё, не на домен)
- backend: `CreateOrder` action + FormRequest, миграция `orders.total_amount` (nullable → backfill → NOT NULL)
- frontend: страница `/orders/create`, состояния empty/error
- qa: Feature `CreateOrderTest` (#[Covers('ORD-AC-001','ORD-AC-002')]), smoke SM-ORD-01

## Вне скоупа
- оплата

## Риски / вопросы к PO
- …
