# Trust & threat boundaries — <продукт>

Skill: `.cursor/skills/architecture-threat-boundaries/SKILL.md`; реализация: `.cursor/skills/application-security-gate/SKILL.md`, `.cursor/skills/platform-security-baseline/SKILL.md`.

## 1. Границы доверия

```mermaid
flowchart LR
  internet((Интернет)) -->|HTTPS| nginx
  subgraph dmz [Публичная зона]
    nginx
  end
  subgraph app [Приложение]
    web[Laravel web] --> db[(PostgreSQL)]
    admin[Filament] --> db
    worker --> db
  end
  nginx --> web
  nginx -->|/admin, allowlist?| admin
```

| Граница | Кто по обе стороны | Контроль |
| --- | --- | --- |
| Интернет → nginx | аноним → прокси | TLS, rate limit, заголовки безопасности |
| nginx → admin | сотрудник → бэк-офис | auth, 2FA?, IP allowlist?, отдельный guard |
| app → db | приложение → данные | сеть compose без публикации порта, отдельный пользователь БД |

## 2. Классификация данных

| Класс | Примеры (DC-*) | Хранение | Передача | Логи |
| --- | --- | --- | --- | --- |
| public | каталог | открыто | HTTPS | можно |
| internal | заказы | БД | HTTPS | без тел запросов |
| personal (ПДн) | телефон, адрес | БД, шифрование? | HTTPS | маскировать |
| secret | токены, пароли | `.env` / secret store, хэш | не передаются | никогда |

## 3. Классы угроз

| Угроза | Где | Мера | Проверка (тест / SEC-ID) |
| --- | --- | --- | --- |
| Broken access control | policies, admin | Policy на каждый mutating action | негативные PHPUnit |
| Injection | запросы, поиск | Eloquent / bindings | SAST, тесты |
| Утечка ПДн в логи | логирование | маскирование | ревью + grep-тест |
| Перебор логина | /login, /admin | throttle 429 | тест |

## 4. Запреты (дисквалифицируют варианты архитектуры)

- Публикация внутренних сервисов (БД, поисковый движок, Redis) наружу.
- Хранение ПДн в открытом виде, если требования задают шифрование.
- Доступ агентов/CI к окружениям кроме dev без явного решения владельца.
