# Architecture vision — <продукт>

| Поле | Значение |
| --- | --- |
| Версия | 0.1 |
| Обновлено | <YYYY-MM-DD>, инкремент `<module>/<NNN>` |
| Владелец | <роль / человек> |
| Связанные | `ADR.md`, `nfr-profile.md`, `threat-boundaries.md`, `data-dictionary.yaml` |

## 1. Контекст

- Что делает система, для кого, ключевые сценарии (ссылки на FR / эпики).
- Внешние системы и пользователи (C4 level 1).

```mermaid
flowchart LR
  user[Пользователь] --> web[Laravel + Inertia/Vue]
  staff[Сотрудник] --> admin[Filament /admin]
  web --> db[(PostgreSQL)]
  admin --> db
  web --> queue[[Очередь]]
```

## 2. Компоненты (C4 level 2)

| Компонент | Технология | Ответственность | Владелец данных (DC-*) |
| --- | --- | --- | --- |
| web | Laravel 12, Inertia, Vue 3 | публичный UI, API | |
| admin | Filament | бэк-офис | |
| worker | Laravel queue | фоновые задачи | |
| db | PostgreSQL | хранение, источник истины | см. `data-dictionary.yaml` |

## 3. Потоки данных

Основные потоки (запись, чтение, копии в индекс/кэш). Каждая копия — с путём синхронизации и parity-тестом (`docs/process/data-spec.md`).

## 4. Деплой

Docker Compose на VPS (окружения, профили compose, health endpoint). Железо и ёмкость — `nfr-profile.md`.

## 5. Принципы и ограничения

- Источник истины — PostgreSQL; копии вторичны.
- Внутренние сервисы не публикуются наружу (`threat-boundaries.md`).
- <ограничения заказчика, лицензии, бюджет>

## 6. Не цели / отложено

| Что | Почему | Когда вернуться |
| --- | --- | --- |
