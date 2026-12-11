# Laravel Boost 2.x

**Пакет:** `laravel/boost` ^2.0 (dev), PHP ≥ 8.2. MCP-сервер + guidelines + skills для Laravel-экосистемы.

| Что | Где |
| --- | --- |
| MCP | `.cursor/mcp.json` → `laravel-boost` → `scripts/dev/laravel-boost-mcp.sh` (`docker compose exec -T app php artisan boost:mcp`) |
| Установка | `composer require --dev "laravel/boost:^2.0"` → `php artisan boost:install` (агент: Cursor; MCP-конфиг Boost не нужен — уже в `.cursor/mcp.json`) |
| Обновление | `post-update-cmd: @php artisan boost:update --ansi` (`templates/laravel-app/composer.scripts.json`) |
| Guidelines проекта | `templates/laravel-app/.ai/guidelines/sdlc-kit.md` → `<app_dir>/.ai/guidelines/` — Boost вставляет их в сгенерированный `AGENTS.md` |
| Свои skills Boost | `<app_dir>/.ai/skills/<name>/SKILL.md` (переопределение одноимённых skills Boost) |

**Граница с китом:** процесс (агенты, гейты, хуки, docflow) — в `.cursor/` кита; Boost даёт знания о фреймворке и версиях пакетов. Правила процесса в `.ai/guidelines/` не дублируем — там только короткие проектные конвенции. Сгенерированные Boost файлы (`boost.json`, guideline-файлы) перегенерируются `boost:update`; секции кита в `AGENTS.md` (из `AGENTS.example.md`) держите вне блока Boost.
