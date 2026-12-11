# Архитектурные слои — Deptrac

**Инструмент:** `deptrac/deptrac` 4.7.x (PHP ≥ 8.2). 0 LLM-токенов.
**Шаблон:** `templates/laravel-app/deptrac.yaml` → `<app_dir>/deptrac.yaml`; скрипт `composer arch:check` (`templates/laravel-app/composer.scripts.json`).
**CI:** `reusable-php-quality.yml`, шаг «Deptrac (architecture layers)» — запускается, только если в каталоге приложения есть `deptrac.yaml` (input `run_deptrac`, по умолчанию `true`). Нет файла — шаг пропускается.

## Слои шаблона

| Слой | Каталоги | Может зависеть от |
| --- | --- | --- |
| Http | `app/Http` | Actions, Services, Domain, Policies, Jobs, Support |
| Livewire | `app/Livewire`, `app/Filament` | то же, что Http |
| Console | `app/Console` | Actions, Services, Domain, Jobs, Support |
| Actions | `app/Actions` | Services, Domain, Jobs, Support |
| Services | `app/Services` | Domain, Jobs, Support |
| Jobs | `app/Jobs`, `Listeners`, `Notifications`, `Mail` | Actions, Services, Domain, Support |
| Policies | `app/Policies` | Domain, Support |
| Domain | `app/Models`, `Enums`, `Data`, `Events`, `Exceptions` | Support |
| Support | `app/Support` | — |
| Providers | `app/Providers` | все |

Слои — стартовая точка. `architect` фиксирует фактические слои в `docs/modules/<module>/design.md` / `decisions.md` и правит `deptrac.yaml` в том же PR; `code-gate` (чек-лист backend) считает новое нарушение Deptrac блокером, а не поводом расширить ruleset.

## Внедрение в существующий проект

1. `composer require --dev "deptrac/deptrac:^4.7"`, скопировать `deptrac.yaml`.
2. `vendor/bin/deptrac analyse --no-progress`; при большом числе нарушений — `vendor/bin/deptrac analyse --formatter=baseline` и `imports: [deptrac.baseline.yaml]`, baseline только сокращать.
